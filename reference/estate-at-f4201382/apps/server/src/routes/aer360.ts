/**
 * AER 360 — the consolidation surface (consolidated architecture v2.0, §11).
 *
 * Three reads and one refresh:
 *
 *   GET  /v1/aer360/overview        the dashboard: the one number, the spend
 *                                   row, the fluctuation series, the rail
 *   GET  /v1/aer360/reconciliation  the child view behind the one number: the
 *                                   exact rows that sum to it, three tiers deep
 *   GET  /v1/currencies             the reporting currencies on offer (§11a)
 *   POST /v1/aer360/refresh         run the pipeline now rather than waiting
 *                                   for the cadence
 *
 * SPEC 11 CLOSED THE PHASE-1 NOTE THAT STOOD HERE. It read: "Levels are carried
 * and displayed but are NOT yet a lens — every route here reads the whole
 * workspace. P2 scopes them by the viewer's overview grant (§3a), and when it
 * does, the change lands in the ledger read and not in these handlers."
 *
 * Both halves have come true, and the second half was the prediction that
 * mattered: `requireScopedCaller` resolves the viewer's granted sight once, and
 * the narrowing itself happens in the LEDGER READ — inside
 * `activeHoldersWithWallets` and `closeRows` — never in a handler below.
 *
 * That placement is the whole safety of it. Every figure these routes report is
 * summed from those two functions, so a caller's headline number is the sum of
 * what the caller may see rather than the estate's total wearing a shortened row
 * list beneath it. A handler that filtered rows after the fact would have shown a
 * level-2 caller a one-number including levels they are not granted sight of: a
 * leak with no row to point at.
 */
import { and, eq } from 'drizzle-orm';
import { z } from 'zod';
import type { FastifyInstance } from 'fastify';
import {
  BITCOIN_ADDRESS_OPENS_LATER_SENTENCE,
  BITCOIN_HELD_PURPOSE_SENTENCE,
  BITCOIN_NOT_HELD_SENTENCE,
  CONNECTIONS_READ_AT_THE_ROOT,
  HOLDINGS_AT_CONNECTIONS_NOT_READ,
  HOLDINGS_AT_EXCHANGES,
  NET_MOVEMENT_BASIS,
  REFUSAL_MESSAGES,
  RefusalError,
  TODAY_MOVEMENT_BASIS,
  bitcoinAddressAbsenceSentence,
  bitcoinPayingOutSentence,
  bitcoinPayingRoadClosedByTheGate,
  currencyDecimals,
  findChain,
  lastDaysInZone,
  periodInWords,
  platformRefusedSentence,
  realmOf,
  todayInZone,
  zoneInWords,
  type Aer360HoldingsView,
  type Aer360PlanView,
  type Aer360RefreshView,
  type BitcoinEstateView,
  type BitcoinWalletReadingView,
  type HoldingsAtConnectionsView,
  type PeriodChoiceWord,
  type PeriodBounds,
} from '@aeraccounts/shared';
import type { AppContext } from '../context.js';
import { evmTokenAddresses } from '../config.js';
import { walletHolders, workspaces } from '../db/schema.js';
import { AapApiError, redactCredentials, refusalSentence } from '../services/aapclient.js';
import { appendAudit } from '../services/audit.js';
import { readBornRegister } from '../services/fundingwallet.js';
import { heldBitcoinOf } from '../services/bitcoin/held.js';
import { readWalletBitcoin } from '../services/bitcoin/holding.js';
import { lastBitcoinGateAnswer } from '../services/bitcoin/payroad.js';
import { requireBitcoinReader } from '../services/bitcoin/road.js';
import { bornWalletById, walletBitcoinAddressOf, walletBitcoinAddresses } from '../services/bitcoin/keypoint.js';
import { takeBitcoinRead } from '../services/bitcoin/limit.js';
import { departmentOfWallet, estateHasDepartments } from '../services/departments.js';
import { bornWalletsOf, nameOf, seatedPeople } from '../services/walletprincipals.js';
import { shownWalletNames } from '../services/walletnames.js';
import { withArchivedStanding } from '../services/walletarchive.js';
import { ROOT_LEVEL } from '@aeraccounts/shared';
import { workspaceCredential } from '../services/provisioning.js';
import { recordSigningGroups, signingGroupView } from '../services/signinggroup.js';
import {
  readFlowMovementByWallet,
  readWalletMovementReport,
} from '../services/walletreport.js';
import {
  WALLET_REPORTS,
  walletReportCsv,
  walletReportFilename,
  type WalletReportName,
} from '../services/walletreportcsv.js';
import {
  NO_SOURCE_MESSAGE,
  readOverview,
  readReconciliation,
  refreshConsolidation,
} from '../services/consolidation.js';
import { holdingsCsv, holdingsFilename } from '../services/holdingscsv.js';
import { readPeriodMeasures } from '../services/periodmeasures.js';
import {
  periodAsked,
  periodQuery,
  periodView,
  resolvePeriod as resolveReportPeriod,
  viewerZone as zoneOfSession,
} from '../services/reportperiod.js';
import { readSpendRow } from '../services/spendrollups.js';
import { offeredCurrencies } from '../services/currencies.js';
import { displayLens } from '../services/displaylens.js';
import {
  requireBaseCurrency,
  requireCaller,
  requireScopedCaller,
  requireSession,
  type ScopedCaller,
} from './guards.js';
import { recordSightRefusal, seesEverything } from '../services/visibility.js';
import { mayDrawRegister } from './exports.js';

export async function registerAer360Routes(app: FastifyInstance, ctx: AppContext): Promise<void> {
  /**
   * The DISPLAY currencies this deployment offers (§11a v2.1). The base is USD
   * and is not on offer to anyone; this list is what the display selector
   * shows. Only a session is required: reading the offer is harmless.
   */
  app.get('/v1/currencies', async (request) => {
    await requireSession(ctx, request);
    return { currencies: await offeredCurrencies(ctx.db) };
  });

  /**
   * The one place this file turns a scoped caller into the argument the ledger
   * reads take, and the one place a narrowed read lands its audit row.
   *
   * `undefined` for a caller who sees everything — the root, under law 1 — so the
   * reads behave exactly as they did before spec 11 for the overwhelming majority
   * of callers, and the narrowing code path is only entered by somebody who is
   * actually standing below the root.
   */
  const scope = async (
    caller: ScopedCaller,
    surface: string,
  ): Promise<ReadonlySet<string> | undefined> => {
    if (caller.sight.holderIds === null) return undefined;
    // AUDITED WHENEVER A READ IS ACTUALLY NARROWED (item 3: "audit rows record
    // sight-refusals like any refusal"). The count is the nodes withheld, never
    // which ones: an audit row naming what a caller could not see would be the
    // leak the refusal exists to prevent.
    //
    // NOTHING WITHHELD LANDS NO ROW. A caller standing below the root who
    // happens to be granted sight of every node has had nothing refused, and a
    // "sight refused" row saying zero would be a refusal that did not happen.
    const withheld = await withheldCount(caller);
    if (withheld > 0) {
      await recordSightRefusal(ctx.db, {
        workspaceId: caller.workspace.id,
        credentialId: caller.session.credentialId,
        surface,
        standing: caller.sight.standing,
        grant: caller.sight.grant,
        withheld: { nodes: withheld },
      });
    }
    return caller.sight.holderIds;
  };

  /** How many of this estate's live nodes this caller may NOT see. */
  const withheldCount = async (caller: ScopedCaller): Promise<number> => {
    const visible = caller.sight.holderIds;
    if (visible === null) return 0;
    const all = await ctx.db
      .select({ id: walletHolders.id })
      .from(walletHolders)
      .where(
        and(
          eq(walletHolders.workspaceId, caller.workspace.id),
          eq(walletHolders.status, 'active'),
        ),
      );
    return all.length - visible.size;
  };

  /**
   * THE CLOCK OF THE PERSON THIS ANSWER IS BEING ISSUED TO (spec 61, count 3).
   *
   * The AEREDIUM CFO, adopted by the founder: "the calculation is to use the
   * clock of the person to whom the report is being issued." The zone is on the
   * SESSION — the browser reports it, the guard records it — so it is read here
   * and nowhere else in this file, and every boundary any room below cuts is cut
   * in it.
   *
   * A SESSION THAT NEVER SAID falls back to UTC and SAYS UTC, in words, on the
   * screen and in the export. That is the honest answer; it is dressing UTC as
   * somebody's local midnight that the ruling forbids.
   */
  const viewerZone = (caller: ScopedCaller): { zone: string; zoneKnown: boolean } =>
    zoneOfSession(caller.session.timeZone);

  /**
   * The period a report was asked for, cut in that zone.
   *
   * THE VOCABULARY IS THE ACCOUNTANT'S EXPORT'S, and it is now literally the
   * same code (spec 78, count 1): `services/reportperiod.ts`. This file used to
   * carry its own near-copy of it, one word short, and the two consolidation
   * questions answering over "any period selected by the user" would have made
   * that a third.
   *
   * WHAT A DRILL-DOWN OPENS ON is still today, because "what has this wallet
   * done today" is the question a person clicking a wallet row is most often
   * asking. The default is stated by this road rather than assumed by the shared
   * one, so no road inherits another's.
   */
  const resolvePeriod = (
    caller: ScopedCaller,
    q: z.infer<typeof periodQuery>,
    now: Date,
    fallback: PeriodChoiceWord = 'today',
  ): { bounds: PeriodBounds; choice: PeriodChoiceWord; days: number | null } => {
    const { zone, zoneKnown } = viewerZone(caller);
    return resolveReportPeriod({ zone, zoneKnown, query: q, now, fallback });
  };

  app.get('/v1/aer360/overview', async (request) => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const baseCurrency = requireBaseCurrency(caller.workspace);
    const q = z
      .object({ days: z.coerce.number().int().min(7).max(365).default(30) })
      .parse(request.query);
    const visibleHolderIds = await scope(caller, 'aer360.overview');
    const { zone, zoneKnown } = viewerZone(caller);
    const view = await readOverview(ctx, {
      workspaceId: caller.workspace.id,
      baseCurrency,
      days: q.days,
      realm: realmOf(caller.workspace.realm),
      // THE SPEND ROW IS CUT IN THIS READER'S OWN CLOCK (spec 78, count 1).
      zone,
      zoneKnown,
      ...(visibleHolderIds ? { visibleHolderIds } : {}),
    });
    return {
      ...view,
      display: await displayLens(ctx, baseCurrency, caller.workspace.displayCurrency),
    };
  });

  /**
   * THE PLAN THE PLATFORM REPORTS, READ LIVE (spec 97, change 2).
   *
   * The Overview shows the plan the access platform reports for this estate's
   * account — never a stored copy, because the estate keeps none: no table of
   * plans, no ceiling of its own, nothing that could disagree with the platform
   * the morning after a raise. Every answer here is one question to the
   * platform, made now, on the workspace's own key: the account (`plan`,
   * `max_tokens`) and its list of credentials, counted as the platform counts
   * them. A ceiling of zero is unlimited, the platform's rule, and the screen
   * says so in words.
   *
   * ITS OWN ROAD, beside the Overview's and not inside it, so that a platform
   * that cannot answer costs the dashboard nothing: the one number, the spend
   * row and the rail are read from the estate's own close, and the plan line
   * alone says the platform could not be read and why — in the platform's own
   * words where it gave any, classified by what it did (refused, failed,
   * unreachable) and never as an outage where it refused.
   *
   * A viewer may read it: it is a fact about the estate every member stands in,
   * and it names no person and no credential.
   */
  app.get('/v1/aer360/plan', async (request): Promise<Aer360PlanView> => {
    const caller = await requireCaller(ctx, request, 'viewer');
    const readAt = new Date().toISOString();
    const absent = (absence: string): Aer360PlanView => ({
      plan: null,
      maxTokens: null,
      activeCredentials: null,
      readAt,
      absence,
      // Not read, so not invented: `absence` says why (spec 101, item 2).
      signingGroup: null,
    });
    if (!ctx.aap || !ctx.master) {
      return absent(
        'This deployment names no access platform (AAP_ADMIN_BASE_URL and AAP_ADMIN_KEY), so there is nothing to ask.',
      );
    }
    const cred = await workspaceCredential({ db: ctx.db, master: ctx.master }, caller.workspace.id);
    if (!cred) {
      return absent(
        'This estate holds no sealed credential for its account yet, so the platform cannot be asked on its behalf.',
      );
    }
    try {
      const [self, tokens] = await Promise.all([ctx.aap.getSelfAccount(cred), ctx.aap.listTokens(cred)]);
      // THE SIGNING GROUP, on the same answer (spec 101, item 2): recorded on
      // the row as a fresh read — the one writer records every platform answer
      // — and said on the Overview by name, from the platform's live answer.
      await recordSigningGroups(ctx.db, caller.workspace.id, self.assignedGroups, new Date(readAt));
      return {
        plan: self.plan || null,
        maxTokens: self.maxTokens,
        activeCredentials: tokens.filter((t) => t.status === 'active').length,
        readAt,
        absence: self.plan ? null : 'The access platform answered, and named no plan for this account.',
        signingGroup: signingGroupView(self.id || cred.accountId, self.assignedGroups),
      };
    } catch (err) {
      if (!(err instanceof AapApiError)) throw err;
      // THE SAME SENTENCES THE REFUSAL ROAD SAYS (spec 97, change 3): nothing
      // answered is told as unreachable, with the transport's words; an answer
      // is told as what the platform did, with the platform's words.
      if (err.status === 0) {
        return absent(`${REFUSAL_MESSAGES.AAP_UNREACHABLE} (${redactCredentials(err.detail)})`);
      }
      return absent(
        platformRefusedSentence({
          platformStatus: err.status,
          platformSaid: redactCredentials(refusalSentence(err)),
        }),
      );
    }
  });

  /**
   * THE WALLETS VIEW (§11c): a query, not a census. The two-fact headline —
   * the total held, and the number of wallets, "as important as the money" —
   * then the answer, which states its own count and sum before its rows.
   * Answered entirely from the latest complete daily close — AND, beside it,
   * THE REGISTER (spec 107a, item 4): the live count of active wallets in the
   * caller's sight and the rows the estate registered at their birth, present
   * whether or not a close has completed. A named person read "0 wallets" the evening his
   * funding wallet was born because the count was the close's alone; the page
   * now says the live count and names the close's beside it.
   */
  app.get('/v1/aer360/wallets', async (request) => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const q = z
      .object({
        min: z.coerce.bigint().optional(),
        max: z.coerce.bigint().optional(),
        holder: z.string().uuid().optional(),
        asset: z.string().max(24).optional(),
        unpriced: z.coerce.boolean().optional(),
        // N days, the founder's ruling: free, bounded only by the record — and
        // now TODAY beside it, the AEREDIUM CFO's own request (spec 61, count 3):
        // "Moved today" offered rather than only a rolling window that "may be a
        // period extending over 2 different calendar days".
        moved: z
          .union([z.literal('today'), z.coerce.number().int().min(1).max(3650)])
          .optional(),
      })
      .parse(request.query);
    const { answerWalletsQuery } = await import('../services/closeread.js');
    const visibleHolderIds = await scope(caller, 'aer360.wallets');
    const realm = realmOf(caller.workspace.realm);
    const now = new Date();
    const { zone, zoneKnown } = viewerZone(caller);

    // MOVED TODAY is read from the movements themselves, because today has no
    // nightly close to difference. MOVED IN THE LAST N DAYS keeps the close
    // subtraction it has always used, with its window now cut at the reader's
    // own midnight instead of at the latest close's UTC date.
    const today =
      q.moved === 'today'
        ? await (async () => {
            const bounds = todayInZone(now, zone, zoneKnown);
            return {
              bounds,
              label: periodInWords(bounds, now),
              zoneSentence: zoneInWords(bounds),
              basis: TODAY_MOVEMENT_BASIS,
              byWallet: await readFlowMovementByWallet(ctx.db, {
                workspaceId: caller.workspace.id,
                baseCurrency: requireBaseCurrency(caller.workspace),
                realm,
                bounds,
                ...(visibleHolderIds ? { visibleHolderIds } : {}),
              }),
            };
          })()
        : undefined;
    const days = typeof q.moved === 'number' ? q.moved : null;
    // N COMPLETE DAYS, ENDING AT THIS READER'S OWN MIDNIGHT (spec 78, count 2).
    //
    // The window used to run from midnight N days back to the moment the
    // question was asked, so the last one day and today overlapped — the
    // reviewer's own complaint, and the reason the law now lives in
    // `lastDaysInZone` rather than being rebuilt here out of
    // `startOfDayDaysBefore`. This room asks for the window; it no longer makes
    // one of its own.
    const movedWindow = days === null ? null : lastDaysInZone(now, zone, zoneKnown, days);

    const answer = await answerWalletsQuery(ctx.db, {
      workspaceId: caller.workspace.id,
      baseCurrency: requireBaseCurrency(caller.workspace),
      realm,
      ...(visibleHolderIds ? { visibleHolderIds } : {}),
      ...(q.min !== undefined ? { minBaseMinor: q.min } : {}),
      ...(q.max !== undefined ? { maxBaseMinor: q.max } : {}),
      ...(q.holder ? { holderId: q.holder } : {}),
      ...(q.asset ? { asset: q.asset } : {}),
      ...(q.unpriced ? { unpricedOnly: true } : {}),
      ...(days !== null ? { movedWithinDays: days } : {}),
      ...(movedWindow
        ? {
            movedWindowStartAt: movedWindow.from,
            movedBoundaryLabel: periodInWords(movedWindow, now),
            movedZoneSentence: zoneInWords({ zone, zoneKnown }),
            movedBasis: NET_MOVEMENT_BASIS,
          }
        : {}),
      ...(today ? { todayMovement: today } : {}),
    });
    // THE REGISTER, IN THE SAME SIGHT (spec 107a, item 4): the same
    // `visibleHolderIds` the close read was narrowed by, so a caller below the
    // root is told the count of the wallets they may see and no other. THE
    // FOUR GROUPS' HELD TOTALS (spec 110, item 5) are the close's own
    // per-wallet figures over EVERY wallet in sight — read again without the
    // room's filters where any were asked, because a group's total is what
    // the level holds and not what the question matched.
    const filtered =
      q.min !== undefined || q.max !== undefined || q.holder !== undefined || q.asset !== undefined || q.unpriced || q.moved !== undefined;
    const whole =
      answer && filtered
        ? await answerWalletsQuery(ctx.db, {
            workspaceId: caller.workspace.id,
            baseCurrency: requireBaseCurrency(caller.workspace),
            realm,
            ...(visibleHolderIds ? { visibleHolderIds } : {}),
          })
        : answer;
    const heldByWallet = new Map<string, bigint | null>(
      (whole?.matches ?? []).map((w) => [w.walletId, w.holdingBaseMinor === null ? null : BigInt(w.holdingBaseMinor)]),
    );
    const register = await readBornRegister(ctx.db, {
      workspaceId: caller.workspace.id,
      ...(visibleHolderIds ? { visibleHolderIds } : {}),
      sourceAccountAddress: caller.workspace.sourceAccountAddress,
      tokens: evmTokenAddresses(ctx.config),
      heldByWallet,
    });
    // THE WALLET FOLLOWS ITS PRINCIPAL (Spec AER360-DEPT-1): each wallet's
    // department, read from its principal through the one reader, on Level 1's
    // register only.
    // THE WALLET'S PRINCIPAL AND SUCCESSOR (Spec AER360-PRINCIPAL-1), on Level
    // 1's register only: "successor: not yet decided" is said by the page
    // where the successor is null. Absent on every other reader's register.
    if (caller.sight.standing.level === ROOT_LEVEL && register.wallets.length > 0) {
      const odb = ctx.onboarding?.db ?? null;
      const people = await seatedPeople(ctx.db, odb, caller.workspace);
      const rows = await bornWalletsOf(ctx.db, caller.workspace.id);
      const byId = new Map(rows.map((r) => [r.id, r]));
      register.wallets = register.wallets.map((w) => {
        const row = byId.get(w.walletId);
        if (!row) return w;
        return {
          ...w,
          principal: {
            email: row.principalEmail,
            name: nameOf(people, row.principalEmail),
            successorEmail: row.successorEmail,
            successorName: nameOf(people, row.successorEmail),
          },
        };
      });
    }
    if (caller.sight.standing.level === ROOT_LEVEL && (await estateHasDepartments(ctx.db, caller.workspace.id))) {
      const odb = ctx.onboarding?.db ?? null;
      register.wallets = await Promise.all(
        register.wallets.map(async (w) => ({
          ...w,
          department: (await departmentOfWallet(ctx.db, odb, { id: w.walletId }))?.department?.name ?? null,
        })),
      );
    }
    // A WALLET THAT STANDS ARCHIVED IS ONE NO PAYMENT MAY LEAVE (Spec AER360-ACTS-1, group 2): no form offers it, and its row says since when.
    register.wallets = await withArchivedStanding(ctx.db, caller.workspace.id, register.wallets);
    return {
      answer,
      register,
      // When null: no night has completed yet, and the screen says WHICH
      // emptiness that is (§11b) rather than showing zeros.
      absence: answer ? null : 'No daily close has completed yet. The Wallets view reads the record; the record begins with the first close.',
      display: await displayLens(
        ctx,
        requireBaseCurrency(caller.workspace),
        caller.workspace.displayCurrency,
      ),
    };
  });

  /**
   * HOLDINGS BY NETWORK AND ASSET (Spec AER360-HOLD-1): one line for each asset
   * on each network, each carrying the wallets that hold it, from the latest
   * complete close.
   *
   * The owner, 10 December 2026: "Insofar as the networks, they need to display
   * the currency of the networks overall for the general view, but also they
   * can be broken down by wallets and amounts."
   *
   * SIGHT IS HELD WHERE EVERY READ OF THIS ROOM HOLDS IT: `scope` resolves what
   * the caller may see, and the lines are summed inside the ledger read
   * (`readHoldingsByNetwork`, over `closeRows`) from those positions alone.
   * This handler removes nothing and adds nothing up.
   *
   * ONE READ FOR THE PAGE AND FOR ITS FILE, so the two cannot differ.
   */
  const readHoldings = async (caller: ScopedCaller, surface: string): Promise<Aer360HoldingsView> => {
    const baseCurrency = requireBaseCurrency(caller.workspace);
    const realm = realmOf(caller.workspace.realm);
    const visibleHolderIds = await scope(caller, surface);
    const { readHoldingsByNetwork } = await import('../services/closeread.js');
    const read = await readHoldingsByNetwork(ctx.db, {
      workspaceId: caller.workspace.id,
      realm,
      ...(visibleHolderIds ? { visibleHolderIds } : {}),
      // THE REGISTER'S OWN GATE, SAID OUTRIGHT (the security reading of
      // `ff76058`, finding 4): the external wallets are answered to exactly
      // the person their register's roads answer, one who may see the whole
      // estate, and to nobody for want of an argument.
      wholeEstate: seesEverything(caller.sight),
    });
    return {
      baseCurrency,
      baseDecimals: currencyDecimals(baseCurrency),
      realm,
      closeDate: read?.closeDate ?? null,
      asOf: read?.asOf ?? null,
      // WHICH EMPTINESS THIS IS (§11b): no night has completed, so there is no
      // figure, and the page says so rather than showing zeros.
      absence: read ? null : 'No daily close has completed yet, so there is nothing to show. The first close gives the first figures.',
      unreadNotPlaced: read?.unreadNotPlaced ?? false,
      groups: read?.groups ?? [],
      display: await displayLens(ctx, baseCurrency, caller.workspace.displayCurrency),
    };
  };

  /**
   * AT EXCHANGES (Spec AER360-CONNECT-1): a heading of the page's, beside
   * the groups above (the estate's own wallets and, since Spec AER360-EXT-1,
   * the external wallets) and in neither. The owner, 10 December 2026: "Connect
   * with other exchanges, centralized exchanges, and wallets. The wallet
   * balance can be visible."
   *
   * WHO SEES IT: a balance at a connection belongs to the whole estate, and is
   * shown to a person who may see the whole estate, by the guard the estate's
   * registers use. A person who sees part of it is shown no connection and no
   * balance, and is told so in one sentence; no connection is read for them.
   *
   * IT IS ADDED TO THE PAGE'S ANSWER AND TO NOTHING ELSE: `readHoldings` is
   * not changed by it, so the heading of the estate's own wallets, its lines,
   * its totals and its file are what they were, and so is the heading of the
   * external wallets.
   */
  const readAtConnections = async (caller: ScopedCaller): Promise<HoldingsAtConnectionsView> => {
    if (!(await mayDrawRegister(ctx, caller, 'balances', 'aer360.holdings.connections'))) {
      return { heading: HOLDINGS_AT_EXCHANGES, withheld: CONNECTIONS_READ_AT_THE_ROOT, connections: [] };
    }
    const { holdingsAtConnections } = await import('../services/connections.js');
    return {
      heading: HOLDINGS_AT_EXCHANGES,
      withheld: null,
      connections: await holdingsAtConnections(ctx, {
        workspaceId: caller.workspace.id,
        baseCurrency: requireBaseCurrency(caller.workspace),
      }),
    };
  };

  /**
   * THE PAGE IS ANSWERED WHATEVER BECOMES OF THE CONNECTIONS (the security
   * reading of pull request 182 at a7fb148, finding 3). As built, anything
   * thrown while the connections were read failed the whole request: a
   * person lost the page of the estate's own wallets to a place outside it,
   * to a table a deploy had left behind, or to a word a provider sent that
   * the database would not keep. The estate's own holdings are read first
   * and are answered as they are; where the read of the connections throws,
   * the heading says in one sentence that they could not be read, and
   * nothing of what was thrown is told to the person.
   *
   * THE CAUSE IS SAID TO THE DEPLOYMENT, by its class and the database's own
   * code where it has one, and never by its words: an error's words may
   * quote what a provider said.
   */
  app.get('/v1/aer360/holdings', async (request): Promise<Aer360HoldingsView> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const view = await readHoldings(caller, 'aer360.holdings');
    let atConnections: HoldingsAtConnectionsView;
    try {
      atConnections = await readAtConnections(caller);
    } catch (err) {
      const code = (err as { code?: unknown } | null)?.code;
      request.log.error(
        { kind: err instanceof Error ? err.name : typeof err, ...(typeof code === 'string' ? { code } : {}) },
        'holdings: what the estate holds at its connections could not be read; the page was answered without it',
      );
      atConnections = { heading: HOLDINGS_AT_EXCHANGES, withheld: null, connections: [], notRead: HOLDINGS_AT_CONNECTIONS_NOT_READ };
    }
    return { ...view, atConnections };
  });

  /**
   * THE SAME LINES AND WALLETS AS A FILE (Spec AER360-HOLD-1): every line and
   * every wallet under it, from the same view the page renders
   * (`holdingscsv.ts`, which adds nothing up), and audited as every download
   * of this estate is.
   */
  app.get('/v1/aer360/holdings.csv', async (request, reply) => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const view = await readHoldings(caller, 'aer360.holdings');
    await appendAudit(ctx.db, {
      workspaceId: caller.workspace.id,
      action: 'export.generated',
      credentialId: caller.session.credentialId,
      detail: { register: 'holdings_by_network', format: 'csv', closeDate: view.closeDate },
    });
    reply
      .header('content-type', 'text/csv; charset=utf-8')
      .header('content-disposition', `attachment; filename="${holdingsFilename(view)}"`);
    return holdingsCsv(view);
  });

  /**
   * THE WALLET DRILL-DOWN AND ITS PER-ASSET SPLIT (spec 61, counts 1 and 2).
   *
   * The AEREDIUM CFO: "able to readily drill down on chosen wallets to see the
   * reasons for the movement — combination of transactions (receipts and
   * payments) and value changes of the digital assets themselves… and also a
   * report that shows the split by individual asset types (quantity and value)
   * that in total are equal to the same overall value displayed."
   *
   * ONE ANSWER CARRYING BOTH REPORTS, deliberately. Two endpoints answered a
   * moment apart could differ by a payment that confirmed between them, and the
   * whole promise of the second report is that it equals the first to the cent.
   *
   * SCOPED THROUGH THE SAME `scope` HELPER as every other read in this room, and
   * a wallet outside the caller's grant refuses exactly as a wallet that does
   * not exist does.
   */
  app.get('/v1/aer360/wallets/:walletId/movement', async (request) => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const baseCurrency = requireBaseCurrency(caller.workspace);
    const { walletId } = z.object({ walletId: z.string().uuid() }).parse(request.params);
    const now = new Date();
    const period = resolvePeriod(caller, periodQuery.parse(request.query), now);
    const visibleHolderIds = await scope(caller, 'aer360.wallet_movement');

    const view = await readWalletMovementReport(ctx.db, {
      workspaceId: caller.workspace.id,
      walletId,
      baseCurrency,
      realm: realmOf(caller.workspace.realm),
      bounds: period.bounds,
      choice: period.choice,
      days: period.days,
      now,
      ...(visibleHolderIds ? { visibleHolderIds } : {}),
    });
    return {
      ...view,
      display: await displayLens(ctx, baseCurrency, caller.workspace.displayCurrency),
    };
  });

  /**
   * THE SAME TWO REPORTS AS A DOWNLOAD (spec 61, count 4).
   *
   * "Each report exports as CSV carrying exactly what the screen shows… so the
   * CFO's spreadsheet agrees with the room to the cent. The export is a download
   * road, audited like the estate's existing exports."
   *
   * Both halves are honoured here. The rows come from the SAME view object the
   * screen renders — see `walletreportcsv.ts`, which performs no arithmetic at
   * all — and the download lands an `export.generated` audit row exactly as
   * every register download already does.
   */
  app.get('/v1/aer360/wallets/:walletId/movement.csv', async (request, reply) => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const baseCurrency = requireBaseCurrency(caller.workspace);
    const { walletId } = z.object({ walletId: z.string().uuid() }).parse(request.params);
    const q = periodQuery
      .extend({ report: z.enum(WALLET_REPORTS).default('movement') })
      .parse(request.query);
    const now = new Date();
    const period = resolvePeriod(caller, q, now);
    const visibleHolderIds = await scope(caller, 'aer360.wallet_movement');

    const view = await readWalletMovementReport(ctx.db, {
      workspaceId: caller.workspace.id,
      walletId,
      baseCurrency,
      realm: realmOf(caller.workspace.realm),
      bounds: period.bounds,
      choice: period.choice,
      days: period.days,
      now,
      ...(visibleHolderIds ? { visibleHolderIds } : {}),
    });
    const report: WalletReportName = q.report;

    await appendAudit(ctx.db, {
      workspaceId: caller.workspace.id,
      action: 'export.generated',
      credentialId: caller.session.credentialId,
      subjectId: walletId,
      detail: {
        register: `wallet_${report}`,
        format: 'csv',
        wallet: view.walletNumber,
        // THE PERIOD THIS FILE COVERS, on the audit row: a download of one
        // wallet over one window is only identifiable afterwards if the window
        // is on the trail beside it, and the zone is part of the window.
        from: view.period.from,
        to: view.period.to,
        timeZone: view.period.timeZone,
        timeZoneStated: view.period.timeZoneKnown,
      },
    });

    reply
      .header('content-type', 'text/csv; charset=utf-8')
      .header(
        'content-disposition',
        `attachment; filename="${walletReportFilename(view, report)}"`,
      );
    return walletReportCsv(view, report);
  });

  /**
   * HOW THIS PERIOD WENT (spec 59, count 5; spec 78, counts 1 and 3): the five
   * component measures the CFO named, each its own figure and each stating its
   * basis in a sentence — and, beneath them, the movement of the estate in the
   * five parts the reviewer's arithmetic adds up.
   *
   * ─── ANY PERIOD THE READER PICKS (spec 78, count 1) ────────────────────────
   *
   * The reviewer: "It would be good if for the two questions — How much has been
   * paid; How this period went — answers could be provided for any period
   * selected by the user." So this road now speaks the whole period vocabulary
   * the accountant's export speaks, out of the one home both read from: today,
   * the last N complete days, this month to date, or an explicit from/to.
   *
   * ─── AND THE DEFAULT IS REPAIRED RATHER THAN CHANGED ───────────────────────
   *
   * With nothing named it is still the current month to date — the period an
   * accountant asking "how did this month go" means — but cut at midnight on the
   * first of THIS READER'S month rather than of UTC's. That was the divergence
   * spec 78 names: every other reporting road on this surface already cut in the
   * viewer's own clock and this one did not, so two figures on one screen were
   * about two different months for most of the world.
   *
   * Scoped like every other read in this room, through the SAME `scope` helper:
   * a caller standing below the root sees the measures of the nodes they are
   * granted sight of, and their sight-refusal lands one audit row.
   */
  /**
   * BITCOIN, HELD AS A STORE OF VALUE (Spec AER360-BTC-1 §6): WHETHER THIS
   * ESTATE HOLDS BITCOIN, AND EACH WALLET'S OWN ADDRESS.
   *
   * The questionnaire asks; the client decides. Where the estate's written
   * charter says the company holds bitcoin (question C9B), this answers the
   * row it holds on and whether that row is open. Where it is OPEN: the
   * founder's sentence about what bitcoin is for here, the one true sentence
   * about moving, and every wallet in this reader's sight with its address on
   * that row — derived at this read from the key's own public point — or the
   * sentence saying why it shows none. Where the charter does not say so,
   * `held` is false and nothing else is said: no address is shown on an estate
   * that does not hold bitcoin.
   *
   * WHERE THE ROW IS CLOSED, NO ADDRESS IS DERIVED AND NONE IS SHOWN (Brief
   * AER360-BTC-1b, finding 8). That is every live estate until moving bitcoin
   * out is built: nothing here can sign a Bitcoin spend, and an address shown
   * is a promise that what is sent to it can be moved again. The estate is
   * told in one sentence that its answer is kept and that its address opens
   * when moving bitcoin out is built; `wallets` is empty and no key's point is
   * read.
   *
   * NO CHAIN IS READ HERE, so this answers whether the Bitcoin road is open or
   * closed. Scoped through the same `scope` helper as every read in this room:
   * a wallet outside the caller's grant is not listed.
   *
   * THE CALLER IS COUNTED BEFORE ANY ADDRESS IS DERIVED (Brief AER360-BTC-1c,
   * rule 2.7). Listing the addresses reads the estate's register and its
   * births on the trail and proves each key's point: work a caller could ask
   * for without end, and as first built there was no count on it. It is now
   * counted against the same limit per caller as the wallet reading's door
   * (`BITCOIN_READS_PER_MINUTE`), before the derivation, and refused in the
   * same sentence (`BITCOIN_READS_LIMITED`) when the limit is met. An answer
   * that derives nothing — not held, the row closed — is not counted.
   */
  app.get('/v1/aer360/bitcoin', async (request): Promise<BitcoinEstateView> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const holds = await heldBitcoinOf(ctx.onboarding, caller.workspace, ctx.bitcoin.mainNetworkOpen);
    if (holds === null) {
      return { held: false, open: false, network: null, networkName: null, purposeSentence: null, movingSentence: null, waitingSentence: null, wallets: [] };
    }
    const { network } = holds;
    if (!holds.open) {
      return {
        held: true,
        open: false,
        network,
        networkName: findChain(network)?.displayName ?? network,
        purposeSentence: null,
        movingSentence: null,
        waitingSentence: BITCOIN_ADDRESS_OPENS_LATER_SENTENCE,
        wallets: [],
      };
    }
    // COUNTED FIRST: nothing is derived for a caller past the limit.
    takeBitcoinRead(ctx.bitcoin.readLimit, caller.session.credentialId);
    const visibleHolderIds = await scope(caller, 'aer360.bitcoin');
    const all = await walletBitcoinAddresses(ctx.db, caller.workspace, network);
    const seen = visibleHolderIds ? all.filter((w) => visibleHolderIds.has(w.holderId)) : all;
    // WHETHER BITCOIN CAN BE SENT FROM HERE TODAY, IN ONE SENTENCE (Spec
    // AER360-BTC-2, item 2), said wherever an address is shown. The truth is
    // the signing gate's: its last answer on the paying road for this
    // deployment, as this estate recorded it. No setting stands behind it.
    // Where that answer closes the road for everybody, the gate's own
    // sentence travels beneath, as the gate gave it. (BTC-2) Until that spec
    // this was the sentence that moving bitcoin out was not yet built.
    const last = await lastBitcoinGateAnswer(ctx.db);
    // THE NAME EACH WALLET SHOWS (Spec AER360-ACTS-1), by the one function.
    const shownName = await shownWalletNames(ctx.db, caller.workspace.id);
    return {
      held: true,
      open: true,
      network,
      networkName: findChain(network)?.displayName ?? network,
      purposeSentence: BITCOIN_HELD_PURPOSE_SENTENCE,
      movingSentence: bitcoinPayingOutSentence(last),
      gateSaid: bitcoinPayingRoadClosedByTheGate(last) ? last?.said ?? null : null,
      waitingSentence: null,
      wallets: seen.map((w) => ({
        walletId: w.walletId,
        walletNumber: w.walletNumber,
        name: shownName(w.walletId, w.name),
        address: w.address,
        absence: w.absence === null ? null : bitcoinAddressAbsenceSentence(w.absence),
      })),
    };
  });

  /**
   * ONE WALLET'S BITCOIN, READ NOW THROUGH EVERY SOURCE THE DEPLOYMENT NAMES
   * (Spec AER360-BTC-1 §4 to §6): the balance in both columns with its "as
   * of", what is arriving apart from it, and the movements with their depth.
   *
   * WHAT THIS ANSWERS, AND WHAT IT REFUSES. A reading, a silence, a wallet
   * with no address, a row that is closed, and an estate that holds no
   * bitcoin are each an ANSWER, in a sentence, on a 200: the person asked for
   * their wallet's bitcoin and is told what stands. A CLOSED road refuses
   * `BITCOIN_ROAD_CLOSED` naming the setting, and a STOPPED one
   * `BITCOIN_SOURCES_DISAGREE`. A wallet outside the caller's grant refuses
   * exactly as a wallet that does not exist does.
   *
   * A HISTORY LONGER THAN ONE READ TAKES IS A READING (Brief AER360-BTC-1c,
   * rule 2.3; the owner's ruling of 13 November 2026). Its balance is whole:
   * each source's own summary of the address, agreed by every source at one
   * block. Its movements are the newest only, and the answer's one field
   * `historyWhole` is false so that the screen says so above them. As first
   * built such a wallet was answered a sentence and shown nothing, and
   * whoever paid it enough times could bring that about.
   *
   * A STOPPED ROAD TELLS THIS CALLER NOTHING OF ANOTHER ESTATE'S WALLET (Brief
   * AER360-BTC-1b, finding 1). The road is the deployment's: the stop that
   * refuses this read may have been met by another estate's. What is thrown
   * here for a road already stopped is the latched refusal — the network, the
   * read, the two tips and the bound. Only the caller whose own read met the
   * difference is told what the sources answered of the address, and that
   * address is one this caller was already shown.
   *
   * A LIMIT PER CALLER (finding 3). A reading asks outside sources for an
   * address's history, so one caller may take `BITCOIN_READS_PER_MINUTE` of
   * them in a minute; beyond it, `BITCOIN_READS_LIMITED` (429) and nothing is
   * read.
   *
   * AND THE CALLER IS COUNTED BEFORE ANYTHING IS DERIVED (Brief
   * AER360-BTC-1c, rule 2.7). As first built this door derived the address of
   * EVERY wallet of the estate to find one, before it asked whether the road
   * was open and before it counted the caller, and did so for a wallet id
   * that did not exist. The order now:
   *
   *   1. the caller is known; not held and a closed row are answered, and
   *      derive nothing;
   *   2. THE ONE WALLET is looked up by its id within the caller's workspace
   *      and sight: one read of the register. A wallet that is not there is
   *      refused as it always was, and nothing is derived, the trail is not
   *      read, and the caller is not counted;
   *   3. the road's own refusal, closed or stopped;
   *   4. the caller is counted against the limit;
   *   5. only then is that one wallet's address derived, and its alone.
   *
   * So what is counted is every request that derives an address: a wallet
   * with no address is counted too, because that it has none is known only
   * by looking for its key's point.
   *
   * READ ONLY: nothing here signs, sends or writes. The translation is
   * resolved and not captured.
   */
  app.get('/v1/aer360/bitcoin/wallets/:walletId', async (request): Promise<BitcoinWalletReadingView> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const { walletId } = z.object({ walletId: z.string().uuid() }).parse(request.params);
    const holds = await heldBitcoinOf(ctx.onboarding, caller.workspace, ctx.bitcoin.mainNetworkOpen);
    if (holds === null) return { state: 'not_held', walletId, sentence: BITCOIN_NOT_HELD_SENTENCE };
    const { network } = holds;
    // THE ROW IS CLOSED: nothing is derived, nothing is read, and the wallet
    // is not looked for. The sentence is the estate's, not the wallet's.
    if (!holds.open) return { state: 'row_closed', walletId, network, sentence: BITCOIN_ADDRESS_OPENS_LATER_SENTENCE };
    const visibleHolderIds = await scope(caller, 'aer360.bitcoin_wallet');
    // THE ONE WALLET, BY ITS ID, WITHIN THE CALLER'S WORKSPACE AND SIGHT: the
    // register's row, and nothing derived. One that is not there is answered
    // as it always was, without any derivation and without a read of the trail.
    const born = await bornWalletById(ctx.db, caller.workspace.id, walletId);
    if (!born || (visibleHolderIds && !visibleHolderIds.has(born.holderId))) {
      throw RefusalError.of('WALLET_NOT_FOUND', { detail: { walletId }, provenance: { source: 'wallets' } });
    }
    // THE ROAD'S OWN REFUSAL COMES FIRST: a road that is closed or stopped
    // says so in its own words, asks no source, and is not counted against
    // the caller as a reading.
    requireBitcoinReader(ctx.bitcoin, network);
    // THEN THE CALLER IS COUNTED, BEFORE ANY DERIVATION: past the limit this
    // refuses, and no point is looked for.
    takeBitcoinRead(ctx.bitcoin.readLimit, caller.session.credentialId);
    // AND ONLY NOW IS THIS ONE WALLET'S ADDRESS DERIVED, AND ITS ALONE.
    const wallet = await walletBitcoinAddressOf(ctx.db, caller.workspace, network, born);
    if (wallet.address === null) {
      return {
        state: 'no_address',
        walletId,
        network,
        sentence: bitcoinAddressAbsenceSentence(wallet.absence ?? 'point_not_held'),
      };
    }
    return readWalletBitcoin(ctx, {
      walletId,
      network,
      address: wallet.address,
      baseCurrency: caller.workspace.baseCurrency,
    });
  });

  app.get('/v1/aer360/period', async (request) => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const baseCurrency = requireBaseCurrency(caller.workspace);
    const now = new Date();
    const period = resolvePeriod(caller, periodQuery.parse(request.query), now, 'month');

    const visibleHolderIds = await scope(caller, 'aer360.period');
    const view = await readPeriodMeasures(ctx.db, {
      workspaceId: caller.workspace.id,
      baseCurrency,
      from: period.bounds.from,
      to: period.bounds.to,
      realm: realmOf(caller.workspace.realm),
      now,
      ...(visibleHolderIds ? { visibleHolderIds } : {}),
    });
    return {
      ...view,
      period: periodView(period, now),
      display: await displayLens(ctx, baseCurrency, caller.workspace.displayCurrency),
    };
  });

  /**
   * HOW MUCH HAS BEEN PAID (spec 78, count 1) — the spend row, over any period.
   *
   * ─── ITS OWN ROAD, AND WHY ─────────────────────────────────────────────────
   *
   * The dashboard's one number, rail and chart are one read of one moment; a
   * period is a QUESTION — which month? — and a reader changing it must not have
   * the whole screen flicker to answer it. That is the reasoning the period
   * panel has always given for its own fetch, and it applies here word for word
   * now that this question takes a period too.
   *
   * The overview still carries the standing row, so a screen that never asks a
   * period never makes a second request.
   *
   * ─── WITH NO PERIOD NAMED, THE ROW IS THE ROW IT HAS ALWAYS BEEN ───────────
   *
   * Last day, last week, the months back, each against the period before it —
   * now cut at this reader's own midnights rather than at UTC's. The offer is
   * ADDED; the default is repaired, not replaced.
   */
  app.get('/v1/aer360/spend', async (request) => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const baseCurrency = requireBaseCurrency(caller.workspace);
    const q = periodQuery.parse(request.query);
    const now = new Date();
    const { zone, zoneKnown } = viewerZone(caller);
    const visibleHolderIds = await scope(caller, 'aer360.spend');
    // A READER WHO NAMED NOTHING GETS THE STANDING ROW, and one who named a
    // period gets that period. The two are different questions and the answer
    // says which it answered, in `period`, rather than leaving a screen to
    // assume it asked what it thinks it asked.
    const asked = periodAsked(q) ? resolvePeriod(caller, q, now, 'month') : null;
    const row = await readSpendRow(ctx.db, {
      workspaceId: caller.workspace.id,
      now,
      zone,
      zoneKnown,
      realm: realmOf(caller.workspace.realm),
      ...(asked ? { bounds: asked.bounds } : {}),
      ...(visibleHolderIds ? { visibleHolderIds } : {}),
    });
    return {
      ...row,
      period: asked ? periodView(asked, now) : null,
      baseCurrency,
      display: await displayLens(ctx, baseCurrency, caller.workspace.displayCurrency),
    };
  });

  app.get('/v1/aer360/reconciliation', async (request) => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const baseCurrency = requireBaseCurrency(caller.workspace);
    const visibleHolderIds = await scope(caller, 'aer360.reconciliation');
    const view = await readReconciliation(ctx, {
      workspaceId: caller.workspace.id,
      baseCurrency,
      realm: realmOf(caller.workspace.realm),
      ...(visibleHolderIds ? { visibleHolderIds } : {}),
    });
    return {
      ...view,
      display: await displayLens(ctx, baseCurrency, caller.workspace.displayCurrency),
    };
  });

  /**
   * Run the pipeline now. Reserved to an author because it writes projections —
   * it moves no money and authorises nothing, but a read-only credential should
   * not be able to make the server go and talk to AAP and the chain.
   *
   * A deployment with no hierarchy source configured REFUSES here by name
   * rather than returning an empty success: "nothing was discovered" and "this
   * deployment cannot discover" are different answers.
   */
  app.post('/v1/aer360/refresh', async (request) => {
    const caller = await requireCaller(ctx, request, 'author', { mutating: true });
    const report = await refreshConsolidation(ctx, caller.workspace.id);
    if (!report) {
      throw RefusalError.of('WORKSPACE_NOT_PROVISIONED', {
        message: NO_SOURCE_MESSAGE,
        provenance: { source: 'aer360_configuration' },
      });
    }
    const view: Aer360RefreshView = {
      discovery: {
        holdersDiscovered: report.discovery.holdersDiscovered,
        holdersUpdated: report.discovery.holdersUpdated,
        holdersRemoved: report.discovery.holdersRemoved,
        walletsDiscovered: report.discovery.walletsDiscovered,
        walletsRemoved: report.discovery.walletsRemoved,
        source: report.discovery.source,
      },
      holdings: {
        taken: report.holdings.taken,
        skipped: report.holdings.skipped,
        source: report.holdings.source,
      },
      spend: report.spend,
      refreshedAt: report.refreshedAt.toISOString(),
    };
    return view;
  });
}

/**
 * The scheduled refresh (§10.4: "refresh cadence is a config, not a promise
 * baked into code"). Zero disables it, and a deployment that cannot consolidate
 * simply logs that it did nothing.
 */
export function startConsolidationSchedule(app: FastifyInstance, ctx: AppContext): () => void {
  const minutes = ctx.config.AER360_REFRESH_MINUTES;
  if (minutes <= 0) return () => undefined;

  let running = false;
  const tick = async (): Promise<void> => {
    if (running) return;
    running = true;
    try {
      const rows = await ctx.db
        .select({ id: workspaces.id })
        .from(workspaces)
        .where(eq(workspaces.status, 'active'));
      let holdings = 0;
      let skipped = 0;
      for (const row of rows) {
        const report = await refreshConsolidation(ctx, row.id);
        if (!report) continue;
        holdings += report.holdings.taken;
        skipped += report.holdings.skipped.length;
      }
      app.log.info({ workspaces: rows.length, holdings, skipped }, 'consolidation refreshed');
    } catch (err) {
      // A failed refresh is not fatal: the last readings stay on screen with
      // their own "as of" moment, which is precisely what §10.4 asks for.
      app.log.error(
        { err: err instanceof Error ? err.message : 'consolidation refresh failed' },
        'consolidation refresh failed',
      );
    } finally {
      running = false;
    }
  };

  const timer = setInterval(() => void tick(), minutes * 60 * 1000);
  timer.unref();
  return () => clearInterval(timer);
}
