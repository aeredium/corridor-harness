/**
 * The approver's inbox (architecture §6.3, §11: "approver inbox including holds").
 *
 * Two kinds of thing wait here, and the distinction matters:
 *
 *  RUNS awaiting the ceremony — a whole payout set, approved once, over a digest
 *  committing to every payment in it.
 *
 *  HELD PAYMENTS — individual instructions AAP's per-transaction threshold
 *  stopped mid-flight. "`held` is a first-class instruction state resolved in the
 *  approver's inbox, never a failure" (§6.2), so they appear as work to do, not
 *  as errors to clear.
 */
import { and, desc, eq, sql } from 'drizzle-orm';
import { z } from 'zod';
import type { FastifyInstance } from 'fastify';
import type { AuthenticationResponseJSON } from '@simplewebauthn/types';
import {
  CLIENT_SEAT_REACH,
  COMPLETED_KINDS,
  COMPLETED_PAGE_DEFAULT,
  COMPLETED_PAGE_MAX,
  RefusalError,
  materiallyDrifted,
  type CompletedRequestsView,
} from '@aeraccounts/shared';
import type { AppContext } from '../context.js';
import { payoutSets } from '../db/schema.js';
import { approvalChallenge, recordApproval, submitForApproval } from '../services/approvals.js';
import { approvalRefusalSentence, lendingApprovalsSaid, mayApprove } from '../services/approvallaw.js';
import { completedKindsInSight, readCompletedRequests } from '../services/completedrequests.js';
import { bookOfReader } from '../services/groups.js';
import { heldInstructions, resolveHold } from '../services/execution.js';
import { viewerZone } from '../services/reportperiod.js';
import { trailPeopleOf } from '../services/trailpeople.js';
import { boundsOfDays, dayText, readCursor } from '../services/trailquery.js';
import { holdingClientSeatOf } from '../services/fundingwallet.js';
import { workspaceBearerToken } from '../services/provisioning.js';
import { charterApprovalFacts, requireCaller, requireScopedCaller, type ScopedCaller } from './guards.js';
import { fiatDepsFrom, fiatEquivalent } from '../services/fiatequivalent.js';
import { awaitingSetView, instructionView, setView } from './views.js';
// What a person may see of the estate's wallets, as the inventory's own roads
// read it (the security reading of pull request 188, finding 6).
import { inventorySightOf } from './inventory.js';

export async function registerApprovalRoutes(
  app: FastifyInstance,
  ctx: AppContext,
): Promise<void> {
  /**
   * Everything waiting on approval — readable by ANY credential the policy
   * admits (founder's ruling, 2 August, evening: "the policy cannot stop on
   * the basis that there is nothing in the policy yet"). Refusing the DOOR
   * because the policy names no approvers would be the application inventing
   * a stop from silence — the same disease the zero-floor ruling cured one
   * door over. Viewing is viewership; ACTING (the approve route below) stays
   * gated on being policy-named, exactly as §4.2 demands.
   */
  app.get('/v1/approvals/inbox', async (request) => {
    // A LENDING WALLET'S CLIENT READS THEIR OWN WALLET'S RUNS HERE (spec 110b,
    // item 3), and nothing else: admitted beside every standing the policy
    // admits, and scoped by `Sight.walletIds` — the wallets whose seat they
    // hold — so a withdrawn client's inbox is empty and nobody else's is
    // narrowed by wallet at all.
    const caller = await requireScopedCaller(ctx, request, ['viewer', 'client']);
    const asClient = caller.session.roles.includes('client');
    const walletIds = caller.sight.walletIds;

    const pending = await ctx.db
      .select()
      .from(payoutSets)
      .where(
        sql`${payoutSets.workspaceId} = ${caller.workspace.id} and ${payoutSets.status} = 'pending_approval'`,
      )
      .orderBy(desc(payoutSets.submittedAt));
    const inSight =
      walletIds === null ? pending : pending.filter((row) => row.walletId !== null && walletIds.has(row.walletId));

    // THE CHARTER, READ ONCE FOR THE WHOLE INBOX (spec 65, count 1). Every row
    // on this page is judged by the same law the approve route enforces, out of
    // the same reading of the same record — a page that offered a button the
    // route would refuse, or withheld one it would honour, is the drift this
    // one decision exists to prevent. A client's press asks no charter's leave
    // (spec 110b), so for a client the charter decides nothing and is not read.
    const charter = asClient ? null : await charterApprovalFacts(ctx, caller);
    // THE WALLET A PAYMENT CARRIES (Spec AER360-INV-1) is said to a person who
    // may see that wallet, and to no other (the security reading of pull
    // request 188, finding 6): read once for the whole inbox.
    const carriesSight = await inventorySightOf(ctx, caller.workspace.id, caller.sight);

    const sets = [];
    for (const row of inSight) {
      const view = await setView(ctx, row, {
        eligibleApproverCredentialIds: caller.eligibleApproverCredentialIds,
        // A CLIENT'S VIEW NAMES NONE OF THE ESTATE'S PEOPLE (the review of PR #129).
        forClient: asClient,
        carriesSight,
      });
      // THE WALLET THE RUN LEAVES FROM, AND ITS SEAT (spec 110b, item 4): a
      // lending wallet's run waits on two conditions, and the inbox says which
      // is missing in the server's words.
      const wallet = await holdingClientSeatOf(ctx.db, row.walletId);
      const seat = wallet?.seat ?? null;
      const lending = wallet?.level === 3;
      const clientPressed =
        lending && seat !== null && view.approval?.clientApprovedByCredentialId === seat.credentialId;
      const approvalsSaid = lendingApprovalsSaid({
        level: wallet?.level ?? 1,
        walletNumber: wallet?.walletNumber ?? null,
        quorumGiven: view.approval?.approvalsGiven ?? 0,
        required: row.approvalsRequired,
        clientPressed,
      });

      if (asClient) {
        // THE CLIENT'S OWN ROW (spec 110b, item 4): every run in their sight is
        // their wallet's; their press stands while they hold the seat and have
        // not pressed over this digest.
        const mine = lending && seat !== null && seat.credentialId === caller.session.credentialId;
        const already = mine && clientPressed;
        sets.push(
          await awaitingSetView(ctx, view, {
            mayApprove: mine && !already,
            blockedReason: already ? 'APPROVER_ALREADY_SIGNED' : mine ? null : 'ROLE_NOT_GRANTED',
            blockedSentence: already ? 'You have already approved this run.' : mine ? null : CLIENT_SEAT_REACH,
            approvalsSaid,
          }),
        );
        continue;
      }

      const verdict = mayApprove(charter!, {
        submitterCredentialId: row.authorCredentialId,
        approverCredentialId: caller.session.credentialId,
      });
      // ALREADY SIGNED IS NOT THE CHARTER'S BUSINESS. It is this run's own
      // record — one approval per credential — so it is read from the run
      // beside the charter's verdict rather than folded into it.
      const alreadySigned = (view.approval?.approvedByCredentialIds ?? []).includes(
        caller.session.credentialId,
      );
      // WHAT IT IS WORTH AS OF NOW (spec 59, count 3). The CFO: "Before
      // approving a payment the approvers would want to know the fiat
      // equivalent value at that time." The decoration is applied HERE, at the
      // one door an approver reads a waiting run through, and it stores nothing:
      // opening the inbox again reads the price again.
      sets.push(
        await awaitingSetView(ctx, view, {
          mayApprove: verdict.may && !alreadySigned,
          blockedReason: alreadySigned
            ? 'APPROVER_ALREADY_SIGNED'
            : verdict.may
              ? null
              : verdict.because === 'not_named'
                ? 'ROLE_NOT_GRANTED'
                : 'SUBMITTER_MAY_NOT_APPROVE',
          // THE SENTENCE IS THE SERVER'S (spec 65, count 3). It names the
          // charter's own reason — the client's answer, the client's count, or
          // the plain absence of both — and a screen cannot compose that from a
          // code without inventing a law the charter never made, which is
          // exactly what the sentence it used to compose did.
          blockedSentence: alreadySigned
            ? 'You have already approved this run.'
            : verdict.may
              ? null
              : approvalRefusalSentence(verdict.because, charter!, { thing: 'a payment run' }),
          approvalsSaid,
        }),
      );
    }

    // A HELD PAYMENT IS A WAITING PAYMENT (spec 59, count 3). It is the same
    // decision — release this money or do not — so it gets the same second
    // column: what it is worth now, and whether that has moved since entry.
    // A CLIENT'S INBOX LISTS NONE (spec 110b): a hold is released by a charter
    // approver as today, and the client's press on the run already stands.
    const held = [];
    for (const row of asClient ? [] : await heldInstructions(ctx, caller.workspace.id)) {
      const view = await instructionView(ctx, row, { carriesSight });
      if (!view) continue;
      const nowValue = await fiatEquivalent(fiatDepsFrom(ctx), {
        asset: view.asset,
        amountAssetMinor: BigInt(view.amountMinor),
        baseCurrency: view.entryValue.baseCurrency,
      });
      held.push({
        ...view,
        setReference: row.setReference,
        nowValue,
        drifted: materiallyDrifted(
          BigInt(view.entryValue.amountBaseMinor),
          nowValue.amountMinor === null ? null : BigInt(nowValue.amountMinor),
        ),
      });
    }

    // WHO IS READING (spec 110b): said so the room can offer a client only the
    // press that is theirs — never the return road, which is an approver's.
    return { sets, held, asClient };
  });

  /**
   * COMPLETED (Spec AER360-TRAIL-1). The owner, 10 December 2026: "For
   * signature requests, we need the completed and the pending." Every request
   * of the kinds this inbox shows that has reached its end, newest first, in
   * pages by a cursor, narrowed by the kind, the person and two dates.
   *
   * THE GUARD IS THE WAITING LIST'S, and so is the sight: the same standings
   * are admitted, and what `Sight.walletIds` narrows there it narrows here,
   * inside the read (`services/completedrequests.ts`) and never in this
   * handler. A client is shown their own wallet's runs, no other kind, and
   * none of the estate's people. It writes nothing.
   */
  app.get('/v1/approvals/completed', async (request): Promise<CompletedRequestsView> => {
    const caller = await requireScopedCaller(ctx, request, ['viewer', 'client']);
    const asClient = caller.session.roles.includes('client');
    const q = z
      .object({
        kind: z.enum(COMPLETED_KINDS).optional(),
        person: z.string().trim().min(1).max(2000).optional(),
        from: dayText.optional(),
        to: dayText.optional(),
        cursor: z.string().max(400).optional(),
        limit: z.coerce.number().int().positive().max(COMPLETED_PAGE_MAX).default(COMPLETED_PAGE_DEFAULT),
      })
      .parse(request.query);
    const walletIds = caller.sight.walletIds;
    const kinds = completedKindsInSight(walletIds);
    const people = await trailPeopleOf(ctx.db, caller.workspace.id);
    // THE PERSON IS ONE OF THE ESTATE'S PEOPLE, as the pull-down offered them.
    // A client is offered none, and may narrow by none.
    let credentialIds: string[] | null = null;
    if (q.person !== undefined) {
      credentialIds = asClient ? null : people.credentialsOf(q.person);
      if (credentialIds === null) {
        throw RefusalError.of('REQUEST_MALFORMED', { detail: { cause: 'that person is not one of this estate’s people' } });
      }
    }
    const { zone } = viewerZone(caller.session.timeZone);
    const page = await readCompletedRequests(ctx.db, people, {
      workspaceId: caller.workspace.id,
      walletIds,
      // (Spec AER360-GROUP-1) A person whose sight is narrowed is shown the requests of the addresses in the book their
      // wallets pay; null is the whole book. Read now, from the estate's own rows.
      payeeAddressIds: (await bookOfReader(ctx.db, caller.workspace.id, caller.sight)).payeeAddressIds,
      readerCredentialId: caller.session.credentialId,
      kind: q.kind ?? null,
      credentialIds,
      ...boundsOfDays(zone, q.from, q.to),
      cursor: readCursor(q.cursor),
      limit: q.limit,
      zone,
    });
    return {
      requests: page.requests,
      nextCursor: page.nextCursor,
      kinds,
      people: asClient ? [] : people.people.map((p) => ({ id: p.id, name: p.name })),
      asClient,
    };
  });

  /**
   * The digest-bound challenge this approver's passkey must sign (§6.3) — or a
   * lending wallet's seated client's (spec 110b, item 4). Either standing opens
   * the door; whose press it is, the ceremony decides under the run's lock.
   */
  app.post('/v1/approvals/:setId/challenge', async (request) => {
    const caller = await requireScopedCaller(ctx, request, ['approver', 'client'], { mutating: true });
    const { setId } = z.object({ setId: z.string().uuid() }).parse(request.params);
    await assertRunInSight(caller, setId);
    return approvalChallenge(
      {
        ctx,
        workspaceId: caller.workspace.id,
        // The estate's own name and the session's standings, so the approver
        // refusal names the room this person is standing in (spec 40).
        workspaceName: caller.workspace.name,
        heldRoles: caller.session.roles,
        credentialId: caller.session.credentialId,
        eligibleApproverCredentialIds: caller.eligibleApproverCredentialIds,
        charter: await charterApprovalFacts(ctx, caller),
      },
      setId,
    );
  });

  app.post('/v1/approvals/:setId/approve', async (request) => {
    const caller = await requireScopedCaller(ctx, request, ['approver', 'client'], { mutating: true });
    const { setId } = z.object({ setId: z.string().uuid() }).parse(request.params);
    const body = z.object({ response: z.unknown() }).parse(request.body);
    await assertRunInSight(caller, setId);

    return recordApproval(
      {
        ctx,
        workspaceId: caller.workspace.id,
        // The estate's own name and the session's standings, so the approver
        // refusal names the room this person is standing in (spec 40).
        workspaceName: caller.workspace.name,
        heldRoles: caller.session.roles,
        credentialId: caller.session.credentialId,
        eligibleApproverCredentialIds: caller.eligibleApproverCredentialIds,
        charter: await charterApprovalFacts(ctx, caller),
        // THE LAST APPROVAL STARTS THE RUN'S EXECUTION (Spec AER360-RUN-ROAD,
        // item 3); how it went is said in this request's log as well as on the run.
        log: request.log,
      },
      { setId, response: body.response as AuthenticationResponseJSON },
    );
  });

  /**
   * A RUN OUTSIDE THE CALLER'S SIGHT IS NOT THERE (spec 110b, item 3; the
   * review of PR #129). A client's sight is their own wallet's runs, and a
   * press naming any other run is answered exactly as `GET /v1/sets/:setId`
   * answers it — "no such run" — BEFORE the ceremony reads the run, so the
   * refusal never says the run's status. Nobody else is narrowed by wallet,
   * and for them this reads nothing.
   */
  const assertRunInSight = async (caller: ScopedCaller, setId: string): Promise<void> => {
    const walletIds = caller.sight.walletIds;
    if (walletIds === null) return;
    const [row] = await ctx.db
      .select({ walletId: payoutSets.walletId })
      .from(payoutSets)
      .where(and(eq(payoutSets.id, setId), eq(payoutSets.workspaceId, caller.workspace.id)));
    if (!row || row.walletId === null || !walletIds.has(row.walletId)) {
      throw RefusalError.of('SET_NOT_EDITABLE', { detail: { cause: 'no such run' } });
    }
  };

  /** Send an approved run back for editing. The digest changes; approvals lapse. */
  app.post('/v1/approvals/:setId/return', async (request) => {
    const caller = await requireCaller(ctx, request, 'approver', { mutating: true });
    const { setId } = z.object({ setId: z.string().uuid() }).parse(request.params);
    const [set] = await ctx.db
      .select()
      .from(payoutSets)
      .where(sql`${payoutSets.id} = ${setId} and ${payoutSets.workspaceId} = ${caller.workspace.id}`);
    if (!set) throw RefusalError.of('SET_NOT_APPROVABLE', { detail: { cause: 'no such run' } });
    if (set.status !== 'pending_approval') {
      throw RefusalError.of('SET_NOT_APPROVABLE', { detail: { status: set.status } });
    }
    await ctx.db
      .update(payoutSets)
      .set({ status: 'draft', submittedAt: null })
      .where(eq(payoutSets.id, setId));
    return { status: 'draft' };
  });

  /** Re-submit a returned run. Convenience; the same guard as /v1/sets/:id/submit. */
  app.post('/v1/approvals/:setId/resubmit', async (request) => {
    const caller = await requireCaller(ctx, request, 'author', { mutating: true });
    const { setId } = z.object({ setId: z.string().uuid() }).parse(request.params);
    return submitForApproval(ctx, {
      workspaceId: caller.workspace.id,
      setId,
      credentialId: caller.session.credentialId,
      log: request.log,
      // The people who may approve it are told once (Spec AER360-118, item 7).
      eligibleApproverCredentialIds: caller.eligibleApproverCredentialIds,
      submitterName: caller.session.displayName,
    });
  });

  // --- held payments -------------------------------------------------------

  app.post('/v1/approvals/held/:instructionId/:action', async (request) => {
    const caller = await requireCaller(ctx, request, 'approver', { mutating: true });
    const { instructionId, action } = z
      .object({ instructionId: z.string().uuid(), action: z.enum(['approve', 'reject']) })
      .parse(request.params);

    if (!ctx.master) throw RefusalError.of('WORKSPACE_NOT_PROVISIONED');
    const bearer = await workspaceBearerToken(
      { db: ctx.db, master: ctx.master },
      caller.workspace.id,
    );
    if (!bearer) throw RefusalError.of('WORKSPACE_NOT_PROVISIONED');

    return resolveHold(ctx, {
      workspaceId: caller.workspace.id,
      instructionId,
      action,
      credentialId: caller.session.credentialId,
      // The gateway derives the approver's identity from the credential
      // authenticated on the connection and AAP refuses a self-approval, so the
      // approver's own credential id travels with the action.
      approverBearer: bearer,
    });
  });
}
