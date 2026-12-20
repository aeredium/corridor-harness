/**
 * THE INVENTORY (Spec AER360-INV-1): the roads.
 *
 *   GET  /v1/inventory                               the register: the inventory wallets, the liquidity providers, the sweep rules and what waits
 *   POST /v1/inventory/changes                       one person asks for a change; it waits on agreement, whatever the count
 *   POST /v1/inventory/changes/{id}/agree/options    the digest-bound challenge, for the agreeing person's own passkey
 *   POST /v1/inventory/changes/{id}/agree            one agreement; the one that meets the charter's count carries the change out
 *   POST /v1/inventory/changes/{id}/withdraw         a change that waits is withdrawn
 *
 * ─── EVERY CHANGE IS A CHANGE AGREED UNDER THE CHARTER ───────────────────────
 *
 * The owner, 18 December 2026: "You cannot hard-code any number. The question
 * is in the policy, and if the policy says one person can do that, then that's
 * what it is. ... The customer decides the policy, and we do what the policy
 * says."
 *
 * HOW MANY MUST AGREE is read from the estate's change governance by the
 * repository's one quorum for a change (`services/changequorum.ts`), under the
 * change's own ceremony, and never from the request: a request that sends a
 * number of its own is refused, as at every change ceremony; and where the
 * governance cannot be read the change is refused by that file's own refusal
 * and never falls to one press.
 *
 * WHO THE CHANGES' ROAD IS FOR: a person who sees the whole estate, at every
 * request of it (the security reading of pull request 188, finding 2;
 * `assertSeesTheWholeEstate`). A person whose sight is of a part of the
 * estate reads what is theirs by the reads below, and is refused the asking,
 * the agreeing and the withdrawing before anything is read.
 *
 * WHO MAY ASK: such a person holding the author's or the approver's
 * standing. WHO MAY AGREE: a person who may sign that change
 * (`requireChangeSigner`) and whose signature the one shared decision
 * (`services/approvallaw.ts`, asked with this change's own facts) lets be one
 * of the eyes. Whether the person who asked counts is that law's verdict.
 *
 * WHERE THE COUNT IS ONE, the change is carried out by ONE AGREEMENT UNDER A
 * PASSKEY, as at every count (the security reading of pull request 188,
 * finding 3). The press that asks carries nothing out and records no
 * agreement, whoever presses: as first built it did both, on the session
 * alone, where the charter counted the person. That person now agrees on the
 * agree road like anybody the charter counts, under their own passkey over
 * the change's digest, and that one agreement meets the count. The answer to
 * the asking says whose agreement the change waits on, by those same two
 * judgments.
 *
 * ─── WHOSE RULES THESE ARE ───────────────────────────────────────────────────
 *
 * This estate's alone. No road here asks the access platform anything but
 * how many must agree to a change, which is the charter's own answer as the
 * platform holds it.
 */
import { z } from 'zod';
import { and, eq, lt } from 'drizzle-orm';
import type { FastifyInstance, FastifyRequest } from 'fastify';
import type { AuthenticationResponseJSON } from '@simplewebauthn/types';
import {
  INVENTORY_CHANGES_ARE_THE_WHOLE_ESTATES_SAID,
  INVENTORY_COUNT_NOT_READ_SAID,
  INVENTORY_NOTHING_MOVES_BY_ITSELF,
  INVENTORY_RULES_ARE_THIS_ESTATES,
  RefusalError,
  type InventoryBooksView,
  type InventoryEntryFormView,
  type InventoryEntryView,
  type InventoryHeldForView,
  type InventoryChangeFamily,
  type InventoryChangeKind,
  type InventoryChangeView,
  type InventoryCountView,
} from '@aeraccounts/shared';
import type { AppContext } from '../context.js';
import { walletHolders, wallets, webauthnCredentials } from '../db/schema.js';
import {
  assertMaySignChange,
  assertQuorumNotRequested,
  changeApprovalFacts,
  changeGovernanceFor,
  changeSignatureRefusal,
  changeSignatureVerdict,
  type ChangeCeremony,
  type ChangeGovernance,
} from '../services/changequorum.js';
import { mayApprove } from '../services/approvallaw.js';
import { unseenWalletRefusal } from '../services/fundingwallet.js';
import {
  INVENTORY_CEREMONY,
  agreeToInventoryChange,
  askInventoryChange,
  inventoryChangeById,
  inventoryRegister,
  sees,
  withdrawInventoryChange,
  type InventoryChangeRow,
  type InventorySight,
} from '../services/inventory.js';
// THE BOOKS: loaded with these roads, so that an inventory wallet's name is
// never ended while its books hold an amount, on whichever road asks.
import {
  inventoryBooksView,
  inventoryEntriesView,
  inventoryEntryForm,
  inventoryHeldFor,
  type InventoryBooksDeps,
} from '../services/inventorybooks.js';
import { evmTokenAddresses } from '../config.js';
import { assertFresh, deriveChallenge } from '../services/stepup.js';
import { seesEverything, sightFor, type Sight } from '../services/visibility.js';
import { buildAuthenticationOptions, verifyAuthentication } from '../services/webauthn.js';
import { requireChangeSigner, requireScopedCaller, type Caller, type ChangeSigner, type ScopedCaller } from './guards.js';

const id = z.string().uuid();

/**
 * WHAT A CHANGE MAY NAME, kind by kind: ids of the estate's own rows, and
 * nothing else. Anything else a body carries is dropped here and reaches
 * nothing. (A count sent with the request is refused before this is read.)
 */
const askBody = z.discriminatedUnion('kind', [
  z.object({ kind: z.literal('provider_mark_put'), payeeId: id }),
  z.object({ kind: z.literal('provider_mark_taken_off'), payeeId: id }),
  // A wallet named as inventory is named by whatever id the page holds for it:
  // an agent's wallet is no row of the register, and is refused in words.
  z.object({ kind: z.literal('inventory_named'), walletId: z.string().min(1).max(200) }),
  z.object({ kind: z.literal('inventory_name_ended'), walletId: id }),
  z.object({ kind: z.literal('sweep_rule_written'), fromWalletId: id, inventoryWalletId: id }),
  z.object({ kind: z.literal('sweep_rule_ended'), fromWalletId: id, inventoryWalletId: id }),
  // THE BOOKS (group 3). An amount is a whole number of the asset's smallest
  // unit, as digits, judged in words by the books' own law; a correction's
  // reason is the one thing a person types.
  z.object({ kind: z.literal('amount_attributed'), inventoryWalletId: id, toWalletId: id, asset: z.string().min(1).max(20), chain: z.string().min(1).max(40), amountMinor: z.string().min(1).max(80) }),
  z.object({ kind: z.literal('books_corrected'), entryId: id, amountMinor: z.string().min(1).max(80), reason: z.string().max(500) }),
]);

const changeParams = z.object({ id });
const agreeBody = z.object({ issuedAtMs: z.number().int().positive(), response: z.record(z.unknown()) });

/** The two ceremonies whose counts the page is told before any press, one for each family. */
const FAMILY_CEREMONY: Readonly<Record<InventoryChangeFamily, ChangeCeremony>> = Object.freeze({
  approved_lists: 'payees.liquidity_provider_mark',
  money_rules: 'inventory.wallet_name',
});

/**
 * WHAT A PERSON MAY SEE OF THE ESTATE'S WALLETS, from the one reading of
 * sight (`services/visibility.ts`): everything, for a person of the whole
 * estate; the lending wallet whose seat they hold, for a client; the wallets
 * of the nodes within their sight, for a person narrowed to a part of the
 * estate.
 */
export async function inventorySightOf(ctx: AppContext, workspaceId: string, sight: Sight): Promise<InventorySight> {
  if (seesEverything(sight)) return { all: true, walletIds: new Set() };
  if (sight.walletIds !== null) return { all: false, walletIds: sight.walletIds };
  const holderIds = sight.holderIds ?? new Set<string>();
  if (holderIds.size === 0) return { all: false, walletIds: new Set() };
  const rows = await ctx.db
    .select({ id: wallets.id, holderId: wallets.holderId })
    .from(wallets)
    .innerJoin(walletHolders, eq(walletHolders.id, wallets.holderId))
    .where(eq(walletHolders.workspaceId, workspaceId));
  return { all: false, walletIds: new Set(rows.filter((r) => holderIds.has(r.holderId)).map((r) => r.id)) };
}

export async function registerInventoryRoutes(app: FastifyInstance, ctx: AppContext): Promise<void> {
  /** The count of each family, as the page is told it before any press; or that it could not be read. */
  const countsFor = async (caller: Caller): Promise<InventoryCountView[]> => {
    const out: InventoryCountView[] = [];
    for (const family of ['approved_lists', 'money_rules'] as const) {
      try {
        const governance = await changeGovernanceFor(ctx, caller.workspace, FAMILY_CEREMONY[family]);
        out.push({ family, approvalsRequired: governance.approvalsRequired, notRead: null });
      } catch (err) {
        if (!(err instanceof RefusalError)) throw err;
        out.push({ family, approvalsRequired: null, notRead: INVENTORY_COUNT_NOT_READ_SAID });
      }
    }
    return out;
  };

  app.get('/v1/inventory', async (request) => {
    // A lending wallet's client reads what is theirs: admitted beside the viewer.
    const caller = await requireScopedCaller(ctx, request, ['viewer', 'client']);
    const sight = await inventorySightOf(ctx, caller.workspace.id, caller.sight);
    const register = await inventoryRegister(ctx.db, caller.workspace.id, sight, caller.session.credentialId);
    return {
      ...register,
      // The counts are the whole estate's to read, with the changes they govern.
      counts: sight.all ? await countsFor(caller) : [],
      wholeEstate: sight.all,
      said: { rules: INVENTORY_RULES_ARE_THIS_ESTATES, nothingMovesByItself: INVENTORY_NOTHING_MOVES_BY_ITSELF },
    };
  });

  /* ─── the books, as a person reads them (group 3) ─────────────────────── */

  const booksDeps = (): InventoryBooksDeps => ({ db: ctx.db, chains: ctx.chains, tokenAddresses: evmTokenAddresses(ctx.config) });

  /**
   * THE BOOKS: for each inventory wallet and each asset on each network, what
   * they attribute to each wallet, what stands with nobody, what is on its
   * way in or out, and the books beside the network. A person whose sight is
   * narrowed, and a client seated on a lending wallet, read the sums of
   * their own wallet and no other client's name, wallet or amount.
   */
  app.get('/v1/inventory/books', async (request): Promise<InventoryBooksView> => {
    const caller = await requireScopedCaller(ctx, request, ['viewer', 'client']);
    return inventoryBooksView(booksDeps(), caller.workspace.id, await inventorySightOf(ctx, caller.workspace.id, caller.sight));
  });

  /** THE ENTRIES, newest first, by the same sight. */
  app.get('/v1/inventory/books/entries', async (request): Promise<{ entries: InventoryEntryView[] }> => {
    const caller = await requireScopedCaller(ctx, request, ['viewer', 'client']);
    const query = z.object({ inventoryWalletId: id.optional() }).parse(request.query);
    const sight = await inventorySightOf(ctx, caller.workspace.id, caller.sight);
    return { entries: await inventoryEntriesView(ctx.db, caller.workspace.id, sight, query.inventoryWalletId) };
  });

  /** HOW MUCH THE INVENTORY HOLDS FOR ONE WALLET: said on that wallet's own page. A wallet outside the reader's sight is, for them, not there. */
  app.get('/v1/inventory/held-for/:id', async (request): Promise<InventoryHeldForView> => {
    const caller = await requireScopedCaller(ctx, request, ['viewer', 'client']);
    const { id: walletId } = changeParams.parse(request.params);
    const sight = await inventorySightOf(ctx, caller.workspace.id, caller.sight);
    if (!sees(sight, walletId)) throw unseenWalletRefusal(walletId);
    return inventoryHeldFor(ctx.db, caller.workspace.id, walletId);
  });

  /**
   * WHAT THE PAYMENT'S ENTRY FORM OFFERS where a payment is entered from an
   * inventory wallet: only what can be paid, and the wallets the books hold
   * something for. `form` is null where the wallet is not named as inventory.
   */
  app.get('/v1/inventory/entry-form/:id', async (request): Promise<{ form: InventoryEntryFormView | null }> => {
    const caller = await requireScopedCaller(ctx, request, 'author');
    const { id: walletId } = changeParams.parse(request.params);
    const sight = await inventorySightOf(ctx, caller.workspace.id, caller.sight);
    // A WALLET OUTSIDE THE READER'S SIGHT IS, FOR THEM, NOT THERE (the security reading of pull request 188, finding
    // 6), as on the read of what the inventory holds for a wallet, above: as first built the form of any inventory
    // wallet was answered to any author, with the liquidity providers and their addresses.
    if (!sees(sight, walletId)) throw unseenWalletRefusal(walletId);
    return { form: await inventoryEntryForm(ctx.db, caller.workspace.id, walletId, sight) };
  });

  /**
   * WHETHER THE CHARTER COUNTS THIS PERSON'S OWN AGREEMENT TO THE CHANGE THEY
   * ASK FOR: that they may sign it (the family's roster where the platform
   * holds one, the approver's standing where it holds none, exactly as
   * `requireChangeSigner` judges), and that the one shared decision lets the
   * person who asked be one of the eyes. It decides what the answer to the
   * asking SAYS under a count of one, and nothing else: the agree road judges
   * the same two things again before it issues a challenge.
   */
  const pressCounts = async (caller: Caller, governance: ChangeGovernance): Promise<boolean> => {
    if (governance.roster) {
      try {
        assertMaySignChange(governance, caller.session.credentialId);
      } catch (err) {
        if (err instanceof RefusalError) return false;
        throw err;
      }
    } else if (!caller.session.roles.includes('approver')) {
      return false;
    }
    const { verdict } = await changeSignatureVerdict(
      ctx,
      caller.workspace,
      governance,
      { proposerCredentialId: caller.session.credentialId, signerCredentialId: caller.session.credentialId },
      caller.eligibleApproverCredentialIds,
    );
    return verdict.may;
  };

  /**
   * THE CHANGES' ROAD IS FOR A PERSON WHO SEES THE WHOLE ESTATE (the security
   * reading of pull request 188, finding 2), at each of its four requests:
   * the asking, the challenge of an agreement, the agreement and the
   * withdrawal. The page offers a change only to such a person; until that
   * finding the server did not hold it. A person whose sight is of a part of
   * the estate was checked only for the wallets a change names in three of
   * its fields, and not at all when agreeing or withdrawing, so the road's
   * answers told them what the reads withhold (what stands with nobody, a
   * payee's name, the estate's open runs, who asked and who agreed), and
   * under a count of one their own agreement attributed the estate's
   * unattributed money to their own wallet.
   *
   * JUDGED FIRST, BEFORE ANYTHING IS READ OR PARSED, and refused in one
   * sentence that is the same whatever was sent: so no answer of the road
   * says whether a change waits, what a payee is called or what the books
   * hold. A standing that cannot be read is the guard's own refusal, and
   * shows nothing.
   */
  const assertSeesTheWholeEstate = (caller: ScopedCaller): void => {
    if (seesEverything(caller.sight)) return;
    throw RefusalError.of('INVENTORY_CHANGE_REFUSED', {
      message: INVENTORY_CHANGES_ARE_THE_WHOLE_ESTATES_SAID,
      detail: { why: 'sight_is_of_a_part_of_the_estate', cause: INVENTORY_CHANGES_ARE_THE_WHOLE_ESTATES_SAID },
      provenance: { source: 'inventory' },
    });
  };

  app.post('/v1/inventory/changes', async (request, reply): Promise<{ change: InventoryChangeView }> => {
    const caller = await requireScopedCaller(ctx, request, ['author', 'approver'], { mutating: true });
    assertSeesTheWholeEstate(caller);
    const raw = request.body as { kind?: unknown } | null;
    const kindAsked = typeof raw?.kind === 'string' && raw.kind in INVENTORY_CEREMONY ? (raw.kind as InventoryChangeKind) : null;
    // THE CHARTER'S NUMBER, AND THE REQUEST'S REFUSED, before anything is read.
    if (kindAsked) assertQuorumNotRequested(request.body, INVENTORY_CEREMONY[kindAsked]);
    const body = askBody.parse(request.body);
    const { kind, ...subject } = body;
    // Read where every change's count is read; a governance that cannot be read refuses here, in that reader's own refusal.
    const governance = await changeGovernanceFor(ctx, caller.workspace, INVENTORY_CEREMONY[kind]);
    const change = await askInventoryChange(ctx.db, {
      workspace: caller.workspace,
      kind,
      subject,
      credentialId: caller.session.credentialId,
      approvalsRequired: governance.approvalsRequired,
      quorum: { source: governance.source, question: governance.question },
      pressCounts: await pressCounts(caller, governance),
    });
    reply.status(change.state === 'waiting' ? 202 : 200);
    return { change };
  });

  /**
   * WHO MAY AGREE TO A CHANGE THAT WAITS, judged the same at both steps and
   * BEFORE a challenge is issued, as the change ceremonies of
   * `routes/payees.ts` and `routes/connections.ts` judge theirs.
   */
  const admitToAgree = async (request: FastifyRequest): Promise<{ signer: ChangeSigner; change: InventoryChangeRow; ceremony: ChangeCeremony }> => {
    // The change is found inside the caller's own estate first, so that its ceremony's own roster is the one asked;
    // and only for a person who sees the whole estate (finding 2), judged before the change is looked for.
    const session = await requireScopedCaller(ctx, request, 'viewer', { mutating: true });
    assertSeesTheWholeEstate(session);
    const { id: changeId } = changeParams.parse(request.params);
    const change = await inventoryChangeById(ctx.db, session.workspace.id, changeId);
    if (!change || change.state !== 'waiting') throw RefusalError.of('INVENTORY_CHANGE_NOT_WAITING', { detail: { changeId }, provenance: { source: 'inventory' } });
    const ceremony = INVENTORY_CEREMONY[change.kind];
    const signer = await requireChangeSigner(ctx, request, ceremony, { mutating: true });
    const { verdict, facts } = await changeSignatureVerdict(
      ctx,
      signer.workspace,
      signer.governance,
      { proposerCredentialId: change.askedByCredentialId, signerCredentialId: signer.session.credentialId },
      signer.eligibleApproverCredentialIds,
    );
    if (!verdict.may) throw changeSignatureRefusal(verdict.because, facts, ceremony);
    return { signer, change, ceremony };
  };

  const stepupSecret = (): string => ctx.config.STEPUP_HMAC_SECRET ?? 'development-stepup-secret';
  const webauthnConfig = { rpID: ctx.config.RP_ID, origin: ctx.config.ORIGIN, rpName: 'AER 360' };

  /** AGREE, step one: the challenge, bound to this change's digest, this person and this ceremony's purpose. */
  app.post('/v1/inventory/changes/:id/agree/options', async (request) => {
    const press = await admitToAgree(request);
    const issuedAtMs = Date.now();
    const challenge = deriveChallenge(stepupSecret(), {
      setDigest: `${press.change.changeDigest}:${issuedAtMs}`,
      credentialId: press.signer.session.credentialId,
      purpose: press.ceremony,
    });
    const options = await buildAuthenticationOptions(webauthnConfig, challenge);
    const own = await ctx.db.select().from(webauthnCredentials).where(eq(webauthnCredentials.credentialId, press.signer.session.credentialId));
    options.allowCredentials = own
      .filter((r) => r.workspaceId === press.signer.workspace.id)
      .map((r) => ({ id: r.webauthnId, type: 'public-key' as const, transports: r.transports as never }));
    return { options, issuedAtMs, digest: press.change.changeDigest };
  });

  /**
   * AGREE, step two: the assertion is verified against the digest of the
   * change that waits now, by the signing credential's own passkey of this
   * estate, and only then is the agreement counted. The agreement that meets
   * the charter's count carries the change out.
   */
  app.post('/v1/inventory/changes/:id/agree', async (request): Promise<{ change: InventoryChangeView }> => {
    const press = await admitToAgree(request);
    const body = agreeBody.parse(request.body);
    assertFresh(new Date(body.issuedAtMs));
    const expectedChallenge = deriveChallenge(stepupSecret(), {
      setDigest: `${press.change.changeDigest}:${body.issuedAtMs}`,
      credentialId: press.signer.session.credentialId,
      purpose: press.ceremony,
    });
    const response = body.response as unknown as AuthenticationResponseJSON;
    if (!response || typeof response.id !== 'string' || response.id.length === 0) {
      throw RefusalError.of('STEP_UP_INVALID', { detail: { cause: 'assertion carried no credential id' } });
    }
    const [stored] = await ctx.db.select().from(webauthnCredentials).where(eq(webauthnCredentials.webauthnId, response.id));
    if (!stored || stored.workspaceId !== press.signer.workspace.id || stored.credentialId !== press.signer.session.credentialId) {
      throw RefusalError.of('STEP_UP_INVALID', { detail: { cause: 'the asserting passkey is not the signing credential' } });
    }
    // STRICTLY NEWER THAN THE PASSKEY'S LAST USE (the security reading of pull request 191, finding 4), as the sign-in
    // holds it, as the agreement to an estate's other changes holds it (`routes/estateacts.ts`), and as the column's own
    // law says: the moment of this challenge must be newer than the last one this passkey was used with. As first
    // joined this road held the moment only to the freshness window and wrote the mark whatever stood: an older
    // challenge that was still fresh verified and moved the mark BACKWARDS, and an assertion already used on a road
    // that relies on the mark was then no longer refused as used. Held here before the assertion is looked at, and
    // again in the write below.
    const used = (): RefusalError => RefusalError.of('STEP_UP_STALE', { detail: { cause: 'challenge already used' } });
    const issuedAt = BigInt(body.issuedAtMs);
    if (issuedAt <= stored.lastAuthAtMs) throw used();
    const verification = await verifyAuthentication(webauthnConfig, response, expectedChallenge, {
      webauthnId: stored.webauthnId,
      publicKey: stored.publicKey,
      signCount: stored.signCount,
      transports: stored.transports as string[],
    });
    // THE MARK MOVES FORWARD ONLY, AND THE WRITE ITSELF HOLDS IT: the condition is in the update's own where clause, so
    // of two presses that verified together under one moment, or under an older and a newer one, only a press newer
    // than what stands is recorded as the passkey's last use, and the other is refused here with nothing agreed.
    const marked = await ctx.db
      .update(webauthnCredentials)
      .set({ signCount: verification.newCounter, lastAuthAtMs: issuedAt })
      .where(and(eq(webauthnCredentials.id, stored.id), lt(webauthnCredentials.lastAuthAtMs, issuedAt)))
      .returning({ id: webauthnCredentials.id });
    if (marked.length === 0) throw used();
    // THE COUNT AND THE PEOPLE AS THEY STAND AT THIS AGREEMENT (the security reading of pull request 188, finding 4):
    // the governance `requireChangeSigner` read for this very press, a moment ago, and the approval law asked with
    // it. How many must agree is that governance's number, whatever the change's row kept from the day it was asked;
    // and each agreement already given is judged again by the two judgments that admitted it: that its person may
    // still sign this change, and that the law still lets them be one of the eyes of a change this person asked for.
    const facts = await changeApprovalFacts(ctx, press.signer.workspace, press.signer.governance, press.signer.eligibleApproverCredentialIds);
    const stillCounts = (credentialId: string): boolean =>
      mayApprove(facts, { submitterCredentialId: press.change.askedByCredentialId, approverCredentialId: credentialId }).may;
    return {
      change: await agreeToInventoryChange(ctx.db, {
        workspace: press.signer.workspace,
        changeId: press.change.id,
        credentialId: press.signer.session.credentialId,
        // THE PASSKEY THAT GAVE THIS AGREEMENT, by its row (the security reading of pull request 191, finding 3). As
        // first joined this road handed on the person's credential and no passkey: an agreement was kept as a person
        // and a date, went on counting after the passkey that gave it was removed, and was recorded under no removal
        // lock. The write now takes that lock, reads this passkey again under it, keeps it with the agreement, and
        // counts no earlier agreement whose passkey no longer stands.
        passkeyId: stored.id,
        standing: { approvalsRequired: press.signer.governance.approvalsRequired, stillCounts },
      }),
    };
  });

  /**
   * WITHDRAW A CHANGE THAT WAITS: by the person who asked for it, or by any
   * person who may sign that change. A person who is neither is refused in a
   * sentence that says who may.
   */
  app.post('/v1/inventory/changes/:id/withdraw', async (request): Promise<{ change: InventoryChangeView }> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer', { mutating: true });
    // Only for a person who sees the whole estate (finding 2), judged before the change is looked for.
    assertSeesTheWholeEstate(caller);
    const { id: changeId } = changeParams.parse(request.params);
    const change = await inventoryChangeById(ctx.db, caller.workspace.id, changeId);
    if (!change || change.state !== 'waiting') throw RefusalError.of('INVENTORY_CHANGE_NOT_WAITING', { detail: { changeId }, provenance: { source: 'inventory' } });
    if (change.askedByCredentialId !== caller.session.credentialId) {
      try {
        await requireChangeSigner(ctx, request, INVENTORY_CEREMONY[change.kind], { mutating: true });
      } catch (err) {
        // Not one who may sign the change: said as that. A governance that could not be read travels as its own refusal.
        if (err instanceof RefusalError && (err.refusal.code === 'CHANGE_SIGNER_NOT_ON_ROSTER' || err.refusal.code === 'ROLE_NOT_GRANTED')) {
          throw RefusalError.of('INVENTORY_CHANGE_WITHDRAWAL_NOT_YOURS', { detail: { changeId }, provenance: { source: 'inventory' } });
        }
        throw err;
      }
    }
    return { change: await withdrawInventoryChange(ctx.db, { workspace: caller.workspace, changeId, credentialId: caller.session.credentialId }) };
  });
}

/** The sight of a signed-in person, for a road that holds a caller and no sight yet. */
export async function inventorySightForCaller(ctx: AppContext, caller: Caller): Promise<InventorySight> {
  return inventorySightOf(ctx, caller.workspace.id, await sightFor(ctx.db, { workspaceId: caller.workspace.id, credentialId: caller.session.credentialId }));
}
