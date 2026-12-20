/**
 * GROUPS OF ADDRESSES AND GROUPS OF WALLETS (Spec AER360-GROUP-1) — the roads.
 *
 *   GET  /v1/groups                              the groups, their members, the bindings, and what waits
 *   POST /v1/groups/changes                      one person asks for a change
 *   POST /v1/groups/changes/{id}/agree/options   the digest-bound challenge, for the agreeing person's own passkey
 *   POST /v1/groups/changes/{id}/agree           one agreement; the one that meets the charter's count carries the change out
 *   POST /v1/groups/changes/{id}/withdraw/options the digest-bound challenge, for the withdrawing person's own passkey
 *   POST /v1/groups/changes/{id}/withdraw        a change that waits is withdrawn, under that passkey
 *
 * ─── EVERY CHANGE IS A CHANGE AGREED UNDER THE CHARTER ──────────────────────
 *
 * By the repository's one quorum for a change (`services/changequorum.ts`),
 * on the road adding a connection walks and a removal that waits on agreement
 * walks. A change to a group of addresses is counted under the ceremony
 * `groups.address_group_change` (the approved lists, question C12D); a change
 * to a group of wallets or to a binding under `groups.wallet_group_change`
 * (the money rules, question C12B).
 *
 *   THE COUNT is read from the estate's change governance and never from the
 *   request: a request that sends a number of its own is refused, as at every
 *   change ceremony. Where the governance cannot be read the change is
 *   refused by that reader's own refusal, and nothing is changed.
 *
 *   TO ASK: the author's or the approver's standing, and the whole estate in
 *   sight. The press only asks, under every count, and the change waits on
 *   agreement: a session alone carries no change out (security reading of
 *   12d4058, finding 3). Under a count of one, one agreement carries it out.
 *
 *   TO AGREE: who may sign the change (`requireChangeSigner`), and whose
 *   signature the one shared decision says may be one of the eyes
 *   (`changeSignatureVerdict`), each under their own passkey's step-up for
 *   the change's ceremony, over the digest kept on the change's row.
 *
 *   TO WITHDRAW: the person who asked, or a person who may sign the change,
 *   with the whole estate in sight, under their own passkey's step-up over
 *   the same digest for the withdrawal's own purpose: a session alone
 *   withdraws no change (Spec AER360-GROUP-2, finding 5).
 *
 * ─── WHAT A PERSON SEES ──────────────────────────────────────────────────────
 *
 * A person of the whole estate sees every group. A person whose sight is
 * narrowed sees the groups of the wallets they may see and the groups of
 * addresses those are bound to, and is told so; they change nothing here.
 *
 * Nothing here asks the access platform anything of a group: it knows nothing
 * of them. It is asked what every change ceremony asks it, the estate's
 * change governance.
 */
import { z } from 'zod';
import { eq } from 'drizzle-orm';
import type { FastifyInstance, FastifyRequest } from 'fastify';
import type { AuthenticationResponseJSON } from '@simplewebauthn/types';
import {
  GROUP_CHANGE_KINDS,
  RefusalError,
  isGroupChangeKind,
  roleNotGrantedError,
  type GroupChangeAnswer,
  type GroupChangeFamily,
  type GroupChangeKind,
  type GroupChangeWhat,
  type GroupsView,
} from '@aeraccounts/shared';
import type { AppContext } from '../context.js';
import { webauthnCredentials } from '../db/schema.js';
import {
  assertQuorumNotRequested,
  changeGovernanceFor,
  changeSignatureRefusal,
  changeSignatureVerdict,
  type ChangeCeremony,
} from '../services/changequorum.js';
import {
  ADDRESS_GROUP_CEREMONY,
  WALLET_GROUP_CEREMONY,
  agreeToGroupChange,
  askGroupChange,
  ceremonyOfKind,
  groupNameKept,
  groupsView,
  waitingGroupChange,
  withdrawGroupChange,
  type GroupChangeRow,
} from '../services/groups.js';
import { assertFresh, deriveChallenge } from '../services/stepup.js';
import { seesEverything, sightFor } from '../services/visibility.js';
import { buildAuthenticationOptions, verifyAuthentication } from '../services/webauthn.js';
import { requireCaller, requireChangeSigner, requireScopedCaller, type Caller, type ChangeSigner } from './guards.js';

/**
 * A GROUP'S NAME, as a request may send it: at least one character that is
 * not a space, and no more than the estate's other names of this kind allow
 * (a department's name is one to sixty characters, `packages/shared`,
 * `departments.ts`). The bound is what the column and a sentence can carry;
 * it is no rule about any payment. It is measured on the name AS IT IS KEPT
 * (`groupNameKept`: one Unicode form, spaces made one), since that form can
 * be longer than what was typed (security reading of 12d4058, finding 6).
 * Which characters a name may hold, and that no two standing names read
 * alike, is judged with the change, in the groups' own refusals.
 */
const groupName = z
  .string()
  .transform((typed) => groupNameKept(typed))
  .pipe(z.string().min(1).max(60));
const id = z.string().uuid();

/** The change a request asks for: its kind, and the rows it is about. Anything else the body carries is dropped here and reaches nothing. */
const whatBody = z.discriminatedUnion('kind', [
  z.object({ kind: z.literal('address_group.make'), name: groupName }),
  z.object({ kind: z.literal('wallet_group.make'), name: groupName }),
  z.object({ kind: z.literal('address_group.rename'), groupId: id, name: groupName }),
  z.object({ kind: z.literal('wallet_group.rename'), groupId: id, name: groupName }),
  z.object({ kind: z.literal('address_group.end'), groupId: id }),
  z.object({ kind: z.literal('wallet_group.end'), groupId: id }),
  z.object({ kind: z.literal('address_group.put_address'), groupId: id, payeeAddressId: id }),
  z.object({ kind: z.literal('address_group.take_address'), groupId: id, payeeAddressId: id }),
  z.object({ kind: z.literal('wallet_group.put_wallet'), groupId: id, walletId: id }),
  z.object({ kind: z.literal('wallet_group.take_wallet'), groupId: id, walletId: id }),
  z.object({ kind: z.literal('binding.make'), walletGroupId: id, addressGroupId: id }),
  z.object({ kind: z.literal('binding.end'), walletGroupId: id, addressGroupId: id }),
]);

const changeParams = z.object({ id });
const agreeBody = z.object({ issuedAtMs: z.number().int().positive(), response: z.record(z.unknown()) });

const CEREMONY_OF_FAMILY: Readonly<Record<GroupChangeFamily, ChangeCeremony>> = Object.freeze({
  approved_lists: ADDRESS_GROUP_CEREMONY,
  money_rules: WALLET_GROUP_CEREMONY,
});

/** What a passkey is asked to sign for when a change of one ceremony is withdrawn: never the purpose an agreement to it is signed for. */
const withdrawalPurposeOf = (ceremony: string): string => `${ceremony}.withdraw`;

export async function registerGroupRoutes(app: FastifyInstance, ctx: AppContext): Promise<void> {
  /**
   * THE WHOLE ESTATE, OR THE STANDING REFUSAL. The groups say what every
   * wallet of the estate pays, so they are changed by a person who may see
   * all of it. A person whose sight is narrowed is refused in the refusal
   * every standing is refused in, naming what the road asks.
   */
  const requireWholeEstate = async (caller: Caller): Promise<void> => {
    const sight = await sightFor(ctx.db, { workspaceId: caller.workspace.id, credentialId: caller.session.credentialId });
    if (seesEverything(sight)) return;
    throw roleNotGrantedError(
      { workspace: caller.workspace.name, held: caller.session.roles, required: null },
      {
        detail: {
          required: 'a person who may see the whole estate',
          cause: 'the estate’s groups say what every wallet of the estate pays, and are changed by a person who may see all of it',
          level: String(sight.standing.level),
        },
        provenance: { source: 'visibility_standings' },
      },
    );
  };

  /** Each family's count as the estate's change governance holds it now, or null where it could not be read. */
  const countFor = async (caller: Caller, ceremony: ChangeCeremony): Promise<{ approvalsRequired: number | null }> => {
    try {
      return { approvalsRequired: (await changeGovernanceFor(ctx, caller.workspace, ceremony)).approvalsRequired };
    } catch (err) {
      if (!(err instanceof RefusalError)) throw err;
      return { approvalsRequired: null };
    }
  };

  app.get('/v1/groups', async (request): Promise<GroupsView> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    // THE COUNTS ARE READ FOR A PERSON WHO MAY ASK FOR A CHANGE, AND FOR NOBODY ELSE (security reading of 12d4058,
    // finding 7): the author's or the approver's standing with the whole estate in sight, which is who the asking
    // road admits. Until that finding every read of the groups asked the access platform for both, and the Wallets
    // page and the entry of a payment make this read on load for every person. A person who may not press is told
    // that the count was not read for the page, and never that it could not be.
    const mayPress = (caller.session.roles.includes('author') || caller.session.roles.includes('approver')) && seesEverything(caller.sight);
    const notAsked = { approvalsRequired: null, notAsked: true };
    return groupsView(ctx.db, caller.workspace.id, caller.sight, {
      approved_lists: mayPress ? await countFor(caller, ADDRESS_GROUP_CEREMONY) : notAsked,
      money_rules: mayPress ? await countFor(caller, WALLET_GROUP_CEREMONY) : notAsked,
    });
  });

  /**
   * THE PRESS THAT ASKS, AND IT ONLY ASKS, UNDER EVERY COUNT (security
   * reading of 12d4058, finding 3). Until that finding, where the count was
   * one, this press carried the change out by itself, with a session and its
   * token and no passkey, on this road's own copy of the judgment of who may
   * sign. A change of the money rules can widen what a wallet pays (a wallet
   * taken out of its group, a group of wallets ended, a binding made), so a
   * session alone must carry none out. Now nothing is carried out here: the
   * change waits, and it is carried out on the agreeing road below, where
   * who may sign is `requireChangeSigner`'s own judgment and every agreement
   * is the person's passkey over the change's digest. Under a count of one
   * that is one agreement, and the person who asked may give it where the
   * approval law counts them.
   */
  app.post('/v1/groups/changes', async (request): Promise<GroupChangeAnswer> => {
    const caller = await requireCaller(ctx, request, ['author', 'approver'], { mutating: true });
    await requireWholeEstate(caller);
    // THE CHARTER'S NUMBER, AND THE REQUEST'S REFUSED, before anything is read. The kind is read from the raw body
    // for this one thing: which family's question the refusal names.
    const rawKind = (request.body as { kind?: unknown } | null)?.kind;
    const sentKind: GroupChangeKind | null = typeof rawKind === 'string' && isGroupChangeKind(rawKind) ? rawKind : null;
    assertQuorumNotRequested(request.body, sentKind ? CEREMONY_OF_FAMILY[GROUP_CHANGE_KINDS[sentKind]] : ADDRESS_GROUP_CEREMONY);
    const what = whatBody.parse(request.body) as GroupChangeWhat;
    const ceremony = ceremonyOfKind(what.kind);
    // Read where every change's count is read; a governance that cannot be read refuses here, in that reader's own refusal.
    const governance = await changeGovernanceFor(ctx, caller.workspace, ceremony);
    return askGroupChange(ctx.db, {
      workspaceId: caller.workspace.id,
      credentialId: caller.session.credentialId,
      what,
      approvalsRequired: governance.approvalsRequired,
      quorum: { source: governance.source, question: governance.question },
    });
  });

  /**
   * WHO MAY AGREE TO A CHANGE THAT WAITS, judged the same at both steps and
   * BEFORE a challenge is issued: a session of this estate; that a change of
   * this id waits here; that the person may sign a change of its family
   * (`requireChangeSigner`) and sees the whole estate; and that the one
   * shared decision (`services/approvallaw.ts`, asked with this change's own
   * facts) lets their signature be one of the eyes. Whether the person who
   * asked counts is that law's verdict.
   */
  const admitToAgree = async (request: FastifyRequest): Promise<{ signer: ChangeSigner; change: GroupChangeRow; ceremony: ChangeCeremony }> => {
    const caller = await requireCaller(ctx, request, 'viewer', { mutating: true });
    const change = await waitingGroupChange(ctx.db, caller.workspace.id, changeParams.parse(request.params).id);
    const ceremony = change.ceremony as ChangeCeremony;
    const signer = await requireChangeSigner(ctx, request, ceremony, { mutating: true });
    await requireWholeEstate(signer);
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

  /** AGREE, step one: the challenge, bound to this change's digest, this person and the change's ceremony. */
  app.post('/v1/groups/changes/:id/agree/options', async (request) => {
    const press = await admitToAgree(request);
    return passkeyOptionsFor(press.signer, press.change, press.ceremony);
  });

  /**
   * A PERSON'S OWN PASSKEY OVER ONE CHANGE'S DIGEST, FOR ONE PURPOSE, verified
   * or refused: the assertion is one over the challenge this road derives
   * from the digest kept on the change's row, the moment it was issued, the
   * pressing credential and the purpose, by a passkey of this estate that is
   * that credential's own. The agreeing road and the withdrawing road both
   * come through here, each with its own purpose, so an assertion collected
   * for one is no assertion for the other.
   */
  const verifyOwnPasskey = async (who: Caller, change: GroupChangeRow, purpose: string, raw: unknown): Promise<void> => {
    const body = agreeBody.parse(raw);
    assertFresh(new Date(body.issuedAtMs));
    const expectedChallenge = deriveChallenge(stepupSecret(), {
      setDigest: `${change.changeDigest}:${body.issuedAtMs}`,
      credentialId: who.session.credentialId,
      purpose,
    });
    const response = body.response as unknown as AuthenticationResponseJSON;
    if (!response || typeof response.id !== 'string' || response.id.length === 0) {
      throw RefusalError.of('STEP_UP_INVALID', { detail: { cause: 'assertion carried no credential id' } });
    }
    const [stored] = await ctx.db.select().from(webauthnCredentials).where(eq(webauthnCredentials.webauthnId, response.id));
    if (!stored || stored.workspaceId !== who.workspace.id || stored.credentialId !== who.session.credentialId) {
      throw RefusalError.of('STEP_UP_INVALID', { detail: { cause: 'the asserting passkey is not the signing credential' } });
    }
    const verification = await verifyAuthentication(webauthnConfig, response, expectedChallenge, {
      webauthnId: stored.webauthnId,
      publicKey: stored.publicKey,
      signCount: stored.signCount,
      transports: stored.transports as string[],
    });
    await ctx.db
      .update(webauthnCredentials)
      .set({ signCount: verification.newCounter, lastAuthAtMs: BigInt(body.issuedAtMs) })
      .where(eq(webauthnCredentials.id, stored.id));
  };

  /** The challenge for that passkey, with the person's own passkeys of this estate as the only ones that may answer. */
  const passkeyOptionsFor = async (who: Caller, change: GroupChangeRow, purpose: string) => {
    const issuedAtMs = Date.now();
    const challenge = deriveChallenge(stepupSecret(), {
      setDigest: `${change.changeDigest}:${issuedAtMs}`,
      credentialId: who.session.credentialId,
      purpose,
    });
    const options = await buildAuthenticationOptions(webauthnConfig, challenge);
    const own = await ctx.db.select().from(webauthnCredentials).where(eq(webauthnCredentials.credentialId, who.session.credentialId));
    options.allowCredentials = own
      .filter((r) => r.workspaceId === who.workspace.id)
      .map((r) => ({ id: r.webauthnId, type: 'public-key' as const, transports: r.transports as never }));
    return { options, issuedAtMs, digest: change.changeDigest };
  };

  /**
   * AGREE, step two: the assertion is verified against the digest of the
   * change that waits now, by the signing credential's own passkey of this
   * estate, and only then is the agreement counted. The agreement that meets
   * the charter's count carries the change out.
   */
  app.post('/v1/groups/changes/:id/agree', async (request): Promise<GroupChangeAnswer> => {
    const press = await admitToAgree(request);
    await verifyOwnPasskey(press.signer, press.change, press.ceremony, request.body);
    return agreeToGroupChange(ctx.db, {
      workspaceId: press.signer.workspace.id,
      changeId: press.change.id,
      credentialId: press.signer.session.credentialId,
      // THE CHANGE GOVERNANCE AS IT STANDS AT THIS PRESS (security reading of 12d4058, finding 2), read a moment ago by
      // `requireChangeSigner` where every change's count is read: the count, and the people who may sign this change,
      // who are the family's roster where the platform holds one and otherwise the people the estate's policy names as
      // approvers, the same list the approval law was asked with. The count kept on the change's row when it was asked
      // is not what an agreement is held to by itself any more.
      now: {
        approvalsRequired: press.signer.governance.approvalsRequired,
        maySign: press.signer.governance.roster ? press.signer.governance.roster.credentialIds : press.signer.eligibleApproverCredentialIds,
        // THE APPROVAL LAW, ASKED AGAIN OF EACH EARLIER SIGNER (Spec AER360-GROUP-2, finding 2): the one shared
        // decision this road asked of the person pressing (`admitToAgree`), with the same governance and the same
        // list of people, and the change's own asker as its row keeps them. At `a192d595` it was asked of the person
        // pressing alone, so an earlier agreement the law would no longer count stayed in the count.
        verdictOf: async (who) => (await changeSignatureVerdict(ctx, press.signer.workspace, press.signer.governance, who, press.signer.eligibleApproverCredentialIds)).verdict,
      },
    });
  });

  /**
   * WHO MAY WITHDRAW A CHANGE THAT WAITS, judged the same at both steps and
   * BEFORE a challenge is issued: the person who asked for it, or any person
   * who may sign that change; and, of either, a person who sees the whole
   * estate, as the asking road and the agreeing road ask (Spec
   * AER360-GROUP-2, finding 5). A person who is neither is refused in a
   * sentence that says who may; a person whose sight is narrowed in the
   * refusal every standing is refused in.
   */
  const admitToWithdraw = async (request: FastifyRequest): Promise<{ caller: Caller; change: GroupChangeRow }> => {
    const caller = await requireCaller(ctx, request, 'viewer', { mutating: true });
    const change = await waitingGroupChange(ctx.db, caller.workspace.id, changeParams.parse(request.params).id);
    if (change.askedByCredentialId !== caller.session.credentialId) {
      try {
        await requireChangeSigner(ctx, request, change.ceremony as ChangeCeremony, { mutating: true });
      } catch (err) {
        // Not one who may sign the change: said as that. A governance that could not be read travels as its own refusal.
        if (err instanceof RefusalError && (err.refusal.code === 'CHANGE_SIGNER_NOT_ON_ROSTER' || err.refusal.code === 'ROLE_NOT_GRANTED')) {
          throw RefusalError.of('GROUP_CHANGE_WITHDRAWAL_NOT_YOURS', { detail: { changeId: change.id }, provenance: { source: 'estate_group_changes' } });
        }
        throw err;
      }
    }
    await requireWholeEstate(caller);
    return { caller, change };
  };

  /** WITHDRAW, step one: the challenge, bound to this change's digest, this person and the withdrawing of a change of its ceremony. */
  app.post('/v1/groups/changes/:id/withdraw/options', async (request) => {
    const press = await admitToWithdraw(request);
    return passkeyOptionsFor(press.caller, press.change, withdrawalPurposeOf(press.change.ceremony));
  });

  /**
   * WITHDRAW, step two: A CHANGE THAT WAITS IS WITHDRAWN UNDER THE PERSON'S
   * OWN PASSKEY, AND NEVER ON A SESSION ALONE (Spec AER360-GROUP-2, finding
   * 5). At `a192d595` this press took a session and its token and nothing
   * else, from the asker or from any person who may sign, and did not ask
   * for the whole estate in sight. A change that narrows what a wallet pays
   * (a wallet put in a group, a binding ended, an address taken out) is a
   * protective act that waits for several agreements; whoever held one such
   * session could end it each time it was asked, with every agreement it had
   * collected. It is the session-only threat the earlier repair closed for
   * carrying a change out, and it is closed here the same way: the passkey's
   * step-up over the digest kept on the change's row, for a purpose of the
   * withdrawal's own, so that an agreement's assertion is no withdrawal's.
   *
   * ASKED OF EVERY WITHDRAWAL, whether or not an agreement has been recorded:
   * the reader asks it "at least once any agreement has been recorded", and
   * one road with no second way through it is the smaller thing to hold.
   */
  app.post('/v1/groups/changes/:id/withdraw', async (request): Promise<GroupChangeAnswer> => {
    const press = await admitToWithdraw(request);
    await verifyOwnPasskey(press.caller, press.change, withdrawalPurposeOf(press.change.ceremony), request.body);
    return withdrawGroupChange(ctx.db, { workspaceId: press.caller.workspace.id, changeId: press.change.id, credentialId: press.caller.session.credentialId });
  });
}
