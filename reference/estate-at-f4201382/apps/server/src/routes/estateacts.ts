/**
 * THREE ACTS ON WHAT AN ESTATE HOLDS (Spec AER360-ACTS-1) — the roads.
 *
 *   GET  /v1/wallets/acts                         each wallet's shown name, its labels, every name it has carried, what waits; and the count
 *   POST /v1/wallets/{walletId}/name              one person asks for a new name; nothing changes
 *   POST /v1/wallets/{walletId}/labels            one person asks for the labels to be changed; nothing changes
 *   POST /v1/estate-changes/{id}/agree/options    the digest-bound challenge, for the agreeing person's own passkey
 *   POST /v1/estate-changes/{id}/agree            one agreement; the one that meets the charter's count carries the change out
 *   POST /v1/estate-changes/{id}/withdraw         a change that waits is withdrawn
 *
 * ─── THE COUNT IS THE CHARTER'S ─────────────────────────────────────────────
 *
 * How many must agree is read from the estate's change governance by the
 * repository's one quorum for a change (`services/changequorum.ts`), under
 * the ceremony of the act (`ACT_CEREMONY`). A request that sends a number of
 * its own is refused, as at every change ceremony; and where the governance
 * cannot be read the change is refused by that file's own refusal, and
 * nothing is recorded.
 *
 * AND IT IS THE CHARTER'S AS IT STANDS AT EACH PRESS (the security reading of
 * pull request 190, finding 1). The governance is read again at every
 * agreement; a change whose count, or where that count is read, is no longer
 * what it was asked under, or which carries an agreement that no longer
 * counts, is not carried out and takes no further agreement
 * (`assertActStandsAsAsked`, `services/estateacts.ts`): it is withdrawn and
 * asked again.
 *
 * ─── WHO MAY STAND AT THEM ──────────────────────────────────────────────────
 *
 *   TO READ: `viewer`, of the wallets in the reader's own sight and no other.
 *   TO ASK for a wallet's name or labels: a person who may prepare a change
 *   in this house (`author`) or who may sign this change; and a person whose
 *   sight is narrowed asks only where they may sign it. Always of a wallet in
 *   their own sight.
 *   TO AGREE: who may sign the change (`requireChangeSigner`), and whose
 *   signature the one shared decision (`services/approvallaw.ts`, asked with
 *   this change's own facts) says may be one of the eyes. Whether the person
 *   who asked counts is that law's verdict, and no rule of these roads'.
 *   TO WITHDRAW: the person who asked, or a person who may sign the change.
 *   TO AGREE AND TO WITHDRAW, of a wallet's change: within the caller's own
 *   sight, as the asking is. A change of a wallet beyond it is answered as no
 *   change at all (`changeOf`).
 */
import { z } from 'zod';
import { and, eq, lt } from 'drizzle-orm';
import type { FastifyInstance, FastifyRequest } from 'fastify';
import type { AuthenticationResponseJSON } from '@simplewebauthn/types';
import {
  ESTATE_ACT_AGREEMENT_NO_LONGER_COUNTS,
  RefusalError,
  estateActAgreedSaid,
  estateActAskedSaid,
  estateActCarriedOutSaid,
  estateActCountNotReadSaid,
  estateActCountSaid,
  estateActWithdrawnSaid,
  roleNotGrantedError,
  type EstateActAnswer,
  type EstateActCountView,
  type PasskeyRemovalLeavesView,
  type PeoplePasskeysView,
  type WalletActsView,
  type WalletArchiveLeavesView,
} from '@aeraccounts/shared';
import type { AppContext } from '../context.js';
import { webauthnCredentials, type EstateActKind } from '../db/schema.js';
import {
  CHANGE_CEREMONIES,
  assertQuorumNotRequested,
  changeGovernanceFor,
  changeSignatureRefusal,
  changeSignatureVerdict,
  type ChangeCeremony,
  type ChangeGovernance,
} from '../services/changequorum.js';
import { mayApprove } from '../services/approvallaw.js';
import {
  ACT_CEREMONY,
  actOf,
  actViewOf,
  agreeToAct,
  assertActStandsAsAsked,
  waitingActOf,
  withdrawAct,
  type ActCarrier,
  type ActLawNow,
  type ActRow,
} from '../services/estateacts.js';
import { askToRemovePasskey, passkeyOfEstate, passkeyRemovalLeaves, peoplePasskeysView, removalCarrier } from '../services/deviceremoval.js';
import { assertFresh, deriveChallenge } from '../services/stepup.js';
import { trailPeopleOf } from '../services/trailpeople.js';
import { seesEverything } from '../services/visibility.js';
import { askToLabelWallet, askToRenameWallet, carryOutLabels, carryOutRename, standingWalletInSight, walletActsView } from '../services/walletacts.js';
import { ARCHIVE_CEREMONY, askToArchiveWallet, askToReturnWallet, carryOutArchive, carryOutReturn, walletArchiveLeaves } from '../services/walletarchive.js';
import { buildAuthenticationOptions, verifyAuthentication } from '../services/webauthn.js';
import { requireChangeSigner, requireScopedCaller, type ChangeSigner, type ScopedCaller } from './guards.js';

/** How each act is carried out, when its count is met. */
const CARRIERS: Readonly<Record<Exclude<EstateActKind, 'passkey.remove'>, ActCarrier>> = Object.freeze({
  'wallet.name': carryOutRename,
  'wallet.labels': carryOutLabels,
  'wallet.archive': carryOutArchive,
  'wallet.return': carryOutReturn,
});

const REMOVE_A_PASSKEY: ChangeCeremony = 'passkeys.remove';
const passkeyParams = z.object({ passkeyId: z.string().uuid() });

const NAME_AND_LABELS: ChangeCeremony = 'wallets.name_and_labels';

const walletParams = z.object({ walletId: z.string().uuid() });
const changeParams = z.object({ id: z.string().uuid() });
const nameBody = z.object({ name: z.string().max(2000) });
const labelsBody = z.object({ labels: z.array(z.string().max(2000)).max(200) });
const agreeBody = z.object({ issuedAtMs: z.number().int().positive(), response: z.record(z.unknown()) });

export async function registerEstateActRoutes(app: FastifyInstance, ctx: AppContext): Promise<void> {
  /**
   * HOW MANY PEOPLE AN ACT TAKES, as a page is told it before any press: the
   * charter's count, read where the act's own road reads it. Where it cannot
   * be read the page is told so, and that the change is refused until it
   * can be.
   */
  const countFor = async (caller: ScopedCaller, ceremony: ChangeCeremony): Promise<EstateActCountView> => {
    // eslint-disable-next-line security/detect-object-injection -- `ceremony` is one of the closed list's own keys.
    const question = CHANGE_CEREMONIES[ceremony].question;
    try {
      const governance = await changeGovernanceFor(ctx, caller.workspace, ceremony);
      return {
        approvalsRequired: governance.approvalsRequired,
        question: governance.question,
        said: estateActCountSaid({ required: governance.approvalsRequired, question: governance.question }),
      };
    } catch (err) {
      if (!(err instanceof RefusalError)) throw err;
      return { approvalsRequired: null, question, said: estateActCountNotReadSaid(question) };
    }
  };

  /** One sentence of what the press did, and the change as it now stands. */
  const answer = async (workspaceId: string, row: ActRow, sentence: (view: ReturnType<typeof actViewOf>) => string): Promise<EstateActAnswer> => {
    const change = actViewOf(row, await trailPeopleOf(ctx.db, workspaceId));
    return { change, sentence: sentence(change) };
  };
  const waitingArgs = (view: ReturnType<typeof actViewOf>) => ({ asks: view.asks, askedBy: view.askedBy, required: view.approvalsRequired, agreedBy: view.agreed.map((one) => one.by) });

  app.get('/v1/wallets/acts', async (request): Promise<WalletActsView> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    return walletActsView(ctx.db, {
      workspaceId: caller.workspace.id,
      visibleHolderIds: caller.sight.holderIds,
      people: await trailPeopleOf(ctx.db, caller.workspace.id),
      nameCount: await countFor(caller, NAME_AND_LABELS),
      archiveCount: await countFor(caller, ARCHIVE_CEREMONY),
    });
  });

  /**
   * WHAT ARCHIVING A WALLET LEAVES, NAMED BEFORE IT IS AGREED (group 2): the
   * balances last read with the moment of each, or that they are not known;
   * the client seated on it; the agents' wallets beneath it; the runs it
   * will undo; and what stands in the way, where anything does. A read of a
   * wallet in the caller's own sight, and nothing else.
   */
  app.get('/v1/wallets/:walletId/archive', async (request): Promise<WalletArchiveLeavesView> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const { walletId } = walletParams.parse(request.params);
    const wallet = await standingWalletInSight(ctx.db, caller.workspace.id, walletId, caller.sight.holderIds);
    return walletArchiveLeaves(ctx.db, caller.workspace, wallet, await trailPeopleOf(ctx.db, caller.workspace.id));
  });

  /**
   * WHO MAY ASK FOR A WALLET'S CHANGE, and the count it is asked under. The
   * request's own count is refused before anything is read; the wallet is
   * looked up inside the caller's sight, so one beyond it is answered exactly
   * as one that is no wallet; the governance is read where every change's
   * count is read, and one that cannot be read refuses here and records
   * nothing. A person who may not prepare a change, and every person whose
   * sight is narrowed, asks only where they may sign this change.
   */
  const admitToAsk = async (request: FastifyRequest, ceremony: ChangeCeremony): Promise<{ caller: ScopedCaller; governance: ChangeGovernance }> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer', { mutating: true });
    assertQuorumNotRequested(request.body, ceremony);
    const maySign = async (): Promise<ChangeGovernance> => {
      try {
        return (await requireChangeSigner(ctx, request, ceremony, { mutating: true })).governance;
      } catch (err) {
        // Not one who may sign the change: said as that. A governance that could not be read travels as its own refusal.
        if (err instanceof RefusalError && (err.refusal.code === 'CHANGE_SIGNER_NOT_ON_ROSTER' || err.refusal.code === 'ROLE_NOT_GRANTED')) {
          throw RefusalError.of('ESTATE_CHANGE_NOT_YOURS_TO_ASK', { detail: { ceremony }, provenance: { source: 'estate_act_changes' } });
        }
        throw err;
      }
    };
    if (caller.session.roles.includes('author') && seesEverything(caller.sight)) {
      return { caller, governance: await changeGovernanceFor(ctx, caller.workspace, ceremony) };
    }
    return { caller, governance: await maySign() };
  };

  app.post('/v1/wallets/:walletId/name', async (request): Promise<EstateActAnswer> => {
    const { caller, governance } = await admitToAsk(request, NAME_AND_LABELS);
    const { walletId } = walletParams.parse(request.params);
    const wallet = await standingWalletInSight(ctx.db, caller.workspace.id, walletId, caller.sight.holderIds);
    const body = nameBody.parse(request.body);
    const row = await askToRenameWallet(ctx.db, {
      workspaceId: caller.workspace.id,
      wallet,
      name: body.name,
      credentialId: caller.session.credentialId,
      approvalsRequired: governance.approvalsRequired,
      quorum: { source: governance.source, question: governance.question },
      people: await trailPeopleOf(ctx.db, caller.workspace.id),
    });
    return answer(caller.workspace.id, row, (view) => estateActAskedSaid(waitingArgs(view)));
  });

  app.post('/v1/wallets/:walletId/labels', async (request): Promise<EstateActAnswer> => {
    const { caller, governance } = await admitToAsk(request, NAME_AND_LABELS);
    const { walletId } = walletParams.parse(request.params);
    const wallet = await standingWalletInSight(ctx.db, caller.workspace.id, walletId, caller.sight.holderIds);
    const body = labelsBody.parse(request.body);
    const row = await askToLabelWallet(ctx.db, {
      workspaceId: caller.workspace.id,
      wallet,
      labels: body.labels,
      credentialId: caller.session.credentialId,
      approvalsRequired: governance.approvalsRequired,
      quorum: { source: governance.source, question: governance.question },
      people: await trailPeopleOf(ctx.db, caller.workspace.id),
    });
    return answer(caller.workspace.id, row, (view) => estateActAskedSaid(waitingArgs(view)));
  });

  /**
   * A WALLET ARCHIVED, AND BROUGHT BACK (group 2): the two askings, by the
   * same people and under the same count, which is the charter's for a
   * change of the money rules. Nothing is changed by either press.
   */
  for (const [road, ask] of [
    ['archive', askToArchiveWallet],
    ['return', askToReturnWallet],
  ] as const) {
    app.post(`/v1/wallets/:walletId/${road}`, async (request): Promise<EstateActAnswer> => {
      const { caller, governance } = await admitToAsk(request, ARCHIVE_CEREMONY);
      const { walletId } = walletParams.parse(request.params);
      const wallet = await standingWalletInSight(ctx.db, caller.workspace.id, walletId, caller.sight.holderIds);
      const row = await ask(ctx.db, {
        workspaceId: caller.workspace.id,
        wallet,
        credentialId: caller.session.credentialId,
        approvalsRequired: governance.approvalsRequired,
        quorum: { source: governance.source, question: governance.question },
        people: await trailPeopleOf(ctx.db, caller.workspace.id),
      });
      return answer(caller.workspace.id, row, (view) => estateActAskedSaid(waitingArgs(view)));
    });
  }

  /**
   * A PASSKEY REMOVED (group 3).
   *
   * TO READ the people and their passkeys: who reads the estate's people
   * today, the invitation register's own readers (an author or an approver),
   * and nobody else. TO ASK: any person who may sign that change, the person
   * whose passkey it is among them; whether their own agreement counts is the
   * approval law's to say. The count is the charter's for a change of who
   * the people are.
   */
  const requirePeopleReader = async (request: FastifyRequest): Promise<ScopedCaller> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    const held = caller.session.roles;
    if (!held.includes('author') && !held.includes('approver')) {
      throw roleNotGrantedError(
        { workspace: caller.workspace.name, held, required: 'author or approver' },
        { detail: { cause: 'the estate’s people and their passkeys are read by an author or an approver, as the invitation register is' }, provenance: { source: 'aap_policy' } },
      );
    }
    return caller;
  };

  app.get('/v1/people/passkeys', async (request): Promise<PeoplePasskeysView> => {
    const caller = await requirePeopleReader(request);
    return peoplePasskeysView(ctx.db, {
      workspaceId: caller.workspace.id,
      readerCredentialId: caller.session.credentialId,
      people: await trailPeopleOf(ctx.db, caller.workspace.id),
      count: await countFor(caller, REMOVE_A_PASSKEY),
    });
  });

  /** WHAT REMOVING A PASSKEY LEAVES, NAMED BEFORE IT IS AGREED. A read, and nothing else. */
  app.get('/v1/people/passkeys/:passkeyId/removal', async (request): Promise<PasskeyRemovalLeavesView> => {
    const caller = await requirePeopleReader(request);
    const passkey = await passkeyOfEstate(ctx.db, caller.workspace.id, passkeyParams.parse(request.params).passkeyId);
    return passkeyRemovalLeaves(ctx, { workspace: caller.workspace, eligibleApproverCredentialIds: caller.eligibleApproverCredentialIds, people: await trailPeopleOf(ctx.db, caller.workspace.id) }, passkey);
  });

  app.post('/v1/people/passkeys/:passkeyId/remove', async (request): Promise<EstateActAnswer> => {
    // The session and the estate first; then the request's own count refused before anything is read.
    await requireScopedCaller(ctx, request, 'viewer', { mutating: true });
    assertQuorumNotRequested(request.body, REMOVE_A_PASSKEY);
    const signer = await requireChangeSigner(ctx, request, REMOVE_A_PASSKEY, { mutating: true });
    const passkey = await passkeyOfEstate(ctx.db, signer.workspace.id, passkeyParams.parse(request.params).passkeyId);
    const people = await trailPeopleOf(ctx.db, signer.workspace.id);
    const row = await askToRemovePasskey(ctx, {
      workspace: signer.workspace,
      eligibleApproverCredentialIds: signer.eligibleApproverCredentialIds,
      people,
      passkey,
      credentialId: signer.session.credentialId,
      approvalsRequired: signer.governance.approvalsRequired,
      quorum: { source: signer.governance.source, question: signer.governance.question },
    });
    return answer(signer.workspace.id, row, (view) => estateActAskedSaid(waitingArgs(view)));
  });

  /**
   * The change of this id of the caller's own estate, whatever its kind; one
   * that is another estate's is answered as no change.
   *
   * AND A WALLET'S CHANGE IS HELD TO THE CALLER'S SIGHT (the security reading
   * of pull request 190, finding 5), as its asking and its reads are. Where
   * the caller sees part of the estate, the wallet the change is of is looked
   * up inside their sight by the one lookup the asking roads use; a change of
   * a wallet beyond it is answered exactly as no change, in the same code and
   * the same sentence, so its sentence, the wallet's number and its names are
   * said to nobody who may not read them. A caller who sees everything is
   * narrowed by nothing, and may still withdraw a change of a wallet that no
   * longer stands. A passkey's change is of no wallet, and is held by who may
   * sign it.
   */
  const changeOf = async (caller: ScopedCaller, request: FastifyRequest): Promise<ActRow> => {
    const { id } = changeParams.parse(request.params);
    const none = (): RefusalError => RefusalError.of('ESTATE_CHANGE_NOT_WAITING', { detail: { changeId: id }, provenance: { source: 'estate_act_changes' } });
    const row = await actOf(ctx.db, caller.workspace.id, id);
    if (!row) throw none();
    if (row.kind === 'passkey.remove' || seesEverything(caller.sight)) return row;
    try {
      await standingWalletInSight(ctx.db, caller.workspace.id, row.subjectId, caller.sight.holderIds ?? new Set());
    } catch (err) {
      if (err instanceof RefusalError) throw none();
      throw err;
    }
    return row;
  };

  /**
   * WHO MAY AGREE TO A CHANGE THAT WAITS, judged the same at both steps and
   * BEFORE a challenge is issued, as the change ceremonies of
   * `routes/connections.ts` and `routes/payees.ts` judge theirs: that the
   * person may sign a change of this ceremony, that the change is this
   * estate's and waits, and that the one shared decision lets their
   * signature be one of the eyes.
   */
  const admitToAgree = async (request: FastifyRequest): Promise<{ signer: ChangeSigner; row: ActRow; ceremony: ChangeCeremony; law: ActLawNow }> => {
    // The estate is known from the session before the change is looked up; the ceremony is the change's own.
    const session = await requireScopedCaller(ctx, request, 'viewer', { mutating: true });
    const found = await changeOf(session, request);
    const ceremony = ACT_CEREMONY[found.kind];
    const signer = await requireChangeSigner(ctx, request, ceremony, { mutating: true });
    const row = await waitingActOf(ctx.db, signer.workspace.id, found.id);
    const { verdict, facts } = await changeSignatureVerdict(
      ctx,
      signer.workspace,
      signer.governance,
      { proposerCredentialId: row.askedByCredentialId, signerCredentialId: signer.session.credentialId },
      signer.eligibleApproverCredentialIds,
    );
    /* THE CHARTER'S LAW FOR THIS CHANGE AS IT STANDS AT THIS PRESS (the
       security reading of pull request 190, finding 1): the count the
       governance holds now and where it holds it, read a moment ago by the
       guard above; and, for each agreement already on the row, the same
       shared decision that has just judged this caller, asked of that
       person with the same facts: who may sign the change, and whether the
       approval law counts them, as both stand now. The change is judged by
       it here, before any challenge is issued, and again inside the write
       that records the agreement (`assertActStandsAsAsked`). */
    const law: ActLawNow = {
      approvalsRequired: signer.governance.approvalsRequired,
      source: signer.governance.source,
      question: signer.governance.question,
      people: await trailPeopleOf(ctx.db, signer.workspace.id),
      noLongerCounts: (credentialId) => {
        const judged = mayApprove(facts, { submitterCredentialId: row.askedByCredentialId, approverCredentialId: credentialId });
        if (judged.may) return null;
        return judged.because === 'not_named' ? ESTATE_ACT_AGREEMENT_NO_LONGER_COUNTS.mayNotSign : ESTATE_ACT_AGREEMENT_NO_LONGER_COUNTS.notCounted;
      },
    };
    await assertActStandsAsAsked(ctx.db, row, law);
    if (!verdict.may) throw changeSignatureRefusal(verdict.because, facts, ceremony);
    return { signer, row, ceremony, law };
  };

  const stepupSecret = (): string => ctx.config.STEPUP_HMAC_SECRET ?? 'development-stepup-secret';
  const webauthnConfig = { rpID: ctx.config.RP_ID, origin: ctx.config.ORIGIN, rpName: 'AER 360' };

  /** AGREE, step one: the challenge, bound to this change's digest, this person and this ceremony. */
  app.post('/v1/estate-changes/:id/agree/options', async (request) => {
    const press = await admitToAgree(request);
    const issuedAtMs = Date.now();
    const challenge = deriveChallenge(stepupSecret(), {
      setDigest: `${press.row.changeDigest}:${issuedAtMs}`,
      credentialId: press.signer.session.credentialId,
      purpose: press.ceremony,
    });
    const options = await buildAuthenticationOptions(webauthnConfig, challenge);
    const own = await ctx.db.select().from(webauthnCredentials).where(eq(webauthnCredentials.credentialId, press.signer.session.credentialId));
    options.allowCredentials = own
      .filter((r) => r.workspaceId === press.signer.workspace.id)
      .map((r) => ({ id: r.webauthnId, type: 'public-key' as const, transports: r.transports as never }));
    return { options, issuedAtMs, digest: press.row.changeDigest };
  });

  /**
   * AGREE, step two: the assertion is verified against the digest of the
   * change that waits now, by the signing credential's own passkey of this
   * estate, and only then is the agreement counted. The agreement that meets
   * the charter's count carries the change out, in the same write.
   */
  app.post('/v1/estate-changes/:id/agree', async (request): Promise<EstateActAnswer> => {
    const press = await admitToAgree(request);
    const body = agreeBody.parse(request.body);
    assertFresh(new Date(body.issuedAtMs));
    const expectedChallenge = deriveChallenge(stepupSecret(), {
      setDigest: `${press.row.changeDigest}:${body.issuedAtMs}`,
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
    // STRICTLY NEWER THAN THE PASSKEY'S LAST USE (the security reading of pull request 190, finding 4), as the sign-in
    // holds it and as the column's own law says: the moment of this challenge must be newer than the last one this
    // passkey was used with. Held here before the assertion is looked at, and again in the write below.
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
    // of two presses that verified together under one moment, or under an older and a newer one, only a press newer than
    // what stands is recorded as the passkey's last use, and the other is refused here with nothing agreed.
    const marked = await ctx.db
      .update(webauthnCredentials)
      .set({ signCount: verification.newCounter, lastAuthAtMs: issuedAt })
      .where(and(eq(webauthnCredentials.id, stored.id), lt(webauthnCredentials.lastAuthAtMs, issuedAt)))
      .returning({ id: webauthnCredentials.id });
    if (marked.length === 0) throw used();
    const { row, carriedOut } = await agreeToAct(ctx.db, {
      workspaceId: press.signer.workspace.id,
      changeId: press.row.id,
      credentialId: press.signer.session.credentialId,
      passkeyId: stored.id,
      law: press.law,
      carry:
        press.row.kind === 'passkey.remove'
          ? removalCarrier(ctx, {
              workspace: press.signer.workspace,
              eligibleApproverCredentialIds: press.signer.eligibleApproverCredentialIds,
              people: await trailPeopleOf(ctx.db, press.signer.workspace.id),
            })
          : CARRIERS[press.row.kind],
    });
    return answer(press.signer.workspace.id, row, (view) =>
      carriedOut
        ? estateActCarriedOutSaid({ done: carriedOut.done, askedBy: view.askedBy, agreedBy: view.agreed.map((one) => one.by), required: view.approvalsRequired })
        : estateActAgreedSaid(waitingArgs(view)),
    );
  });

  /**
   * WITHDRAW A CHANGE THAT WAITS: by the person who asked for it, or by any
   * person who may sign that change. It is recorded who withdrew it and
   * when, and nothing is changed. A person who is neither is refused in a
   * sentence that says who may.
   */
  app.post('/v1/estate-changes/:id/withdraw', async (request): Promise<EstateActAnswer> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer', { mutating: true });
    const found = await changeOf(caller, request);
    const waits = await waitingActOf(ctx.db, caller.workspace.id, found.id);
    if (waits.askedByCredentialId !== caller.session.credentialId) {
      try {
        await requireChangeSigner(ctx, request, ACT_CEREMONY[waits.kind], { mutating: true });
      } catch (err) {
        if (err instanceof RefusalError && (err.refusal.code === 'CHANGE_SIGNER_NOT_ON_ROSTER' || err.refusal.code === 'ROLE_NOT_GRANTED')) {
          throw RefusalError.of('ESTATE_CHANGE_WITHDRAWAL_NOT_YOURS', { detail: { changeId: waits.id }, provenance: { source: 'estate_act_changes' } });
        }
        throw err;
      }
    }
    const withdrawn = await withdrawAct(ctx.db, { workspaceId: caller.workspace.id, changeId: waits.id, credentialId: caller.session.credentialId });
    return answer(caller.workspace.id, withdrawn, (view) => estateActWithdrawnSaid({ asks: view.asks, by: view.withdrawnBy ?? view.askedBy }));
  });
}
