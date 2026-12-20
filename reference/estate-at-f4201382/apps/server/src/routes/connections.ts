/**
 * CONNECTIONS (Spec AER360-CONNECT-1) — the roads.
 *
 *   GET  /v1/connections                     the kinds, the providers of each, and the estate's connections
 *   POST /v1/connections                     one person asks for a connection; it is read once, then waits
 *   POST /v1/connections/{id}/sign/options   the digest-bound challenge, for the approver's own passkey
 *   POST /v1/connections/{id}/sign           one approval; the one that meets the charter's number makes the connection
 *   POST /v1/connections/{id}/remove         one person removes it, and its sealed secret is destroyed
 *
 * And, since Spec AER360-CONNECT-3, for a connection that stands:
 *
 *   POST /v1/connections/{id}/deposit-address               where one asset on one network is sent to reach the
 *                                                           account, read from the provider at this moment
 *   POST /v1/connections/{id}/deposit-address/put-forward   that address, read again, put forward as a payee by the
 *                                                           payees' own road; it approves nothing
 *
 * The owner, 12 December 2026: "you need to build this in a generic way and
 * leave it to the user to fill the gap". No road here is written for one
 * provider, and none answers anything a client supplied: every answer is a
 * `ConnectionView`, which has no place for it.
 *
 * ─── WHO MAY STAND AT THEM ──────────────────────────────────────────────────
 *
 * A connection belongs to the whole estate. Every road here is opened only to
 * a person who may see the whole estate, by the guard the estate's registers
 * use (`mayDrawRegister`, `routes/exports.ts`); a person who sees part of it
 * is told so in one sentence and is shown no connection. Beyond that:
 *
 *   TO READ: `viewer`, the floor every credential the policy knows holds.
 *   TO ASK, AND TO REMOVE: `author`, who may prepare a change in this house.
 *   TO APPROVE: who may sign a change (`requireChangeSigner`), and whose
 *   signature the one shared decision says may be one of the eyes.
 *
 * ─── THE NUMBER IS THE CHARTER'S ────────────────────────────────────────────
 *
 * How many must approve is read from the estate's change governance by the
 * repository's one quorum for a change (`services/changequorum.ts`), under the
 * ceremony `connections.add`. A request that sends a number of its own is
 * refused, as at every change ceremony.
 */
import { z } from 'zod';
import { eq } from 'drizzle-orm';
import type { FastifyInstance, FastifyRequest } from 'fastify';
import type { AuthenticationResponseJSON } from '@simplewebauthn/types';
import {
  CONNECTIONS_READ_AT_THE_ROOT,
  CONNECTION_FIELD_MAX,
  RefusalError,
  isPutForwardNotSettled,
  isRefusalCode,
  type ConnectionAddressPutForwardView,
  type ConnectionChangeView,
  type ConnectionDepositAddressView,
  type ConnectionsView,
  type PutForwardNotSettledView,
  type Refusal,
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
import { estateAddressesPutForward, estateConnectionsView } from '../services/estateconnections.js';
import {
  PUT_FORWARD_NOT_SETTLED_STATUS,
  addressesPutForward,
  approveConnection,
  askConnection,
  connectionKindsView,
  connectionsCeilingView,
  connectionsHeld,
  listConnections,
  ownConnection,
  putDepositAddressForward,
  readDepositAddress,
  removeConnection,
  type ConnectionRow,
  type ProposeOnThePayeesRoad,
} from '../services/connections.js';
import { EXTERNAL_WALLET_PRESS_HEADER, openExternalWalletPress } from '../services/externalwalletpress.js';
import { assertFresh, deriveChallenge } from '../services/stepup.js';
import { sightFor } from '../services/visibility.js';
import { buildAuthenticationOptions, verifyAuthentication } from '../services/webauthn.js';
import { mayDrawRegister } from './exports.js';
import { requireChangeSigner, requireScopedCaller, type ChangeSigner, type ScopedCaller } from './guards.js';

/** The surface a withheld read of these roads is recorded under. */
export const CONNECTIONS_SURFACE = 'connections';

/** The change ceremony a connection is added under, on the closed list of them. */
const ADD_A_CONNECTION: ChangeCeremony = 'connections.add';

/**
 * THE KIND AND THE PROVIDER ARE TAKEN AS THEY WERE SENT (Spec
 * AER360-CONNECT-2): each is matched, whole, against the list, so nothing is
 * trimmed from either before it is matched. As built both were trimmed, and
 * an identifier with a space after it was read as the one without. Anything
 * else the body carries beside these four is dropped here and reaches nothing.
 */
const askBody = z.object({
  kind: z.string().min(1).max(40),
  providerId: z.string().min(1).max(80),
  name: z.string().max(400),
  supplied: z.record(z.string().max(CONNECTION_FIELD_MAX)),
});

const connectionParams = z.object({ id: z.string().uuid() });

const signBody = z.object({
  issuedAtMs: z.number().int().positive(),
  response: z.record(z.unknown()),
});

/** The asset and the network a deposit address is asked for: each an identifier of the estate's own list, matched whole by the service. */
const addressBody = z.object({
  asset: z.string().min(1).max(40),
  chain: z.string().min(1).max(64),
});

/** And, to put it forward, the address the person was shown. */
const putForwardBody = addressBody.extend({ address: z.string().min(1).max(200) });

/**
 * THE ONE PLACE WHERE THE PAYEES' OWN ROAD IS ASKED TO MAKE A PROPOSAL (Spec
 * AER360-CONNECT-3). It is ASKED, and not copied and not changed: the request
 * is put to `POST /v1/payees` itself, inside this server, as the person who
 * pressed, under that person's own session and its own token. So every
 * judgment of that road is made by that road and by nothing here: who may
 * prepare a payee, the network, the address's form, whether the charter lets
 * a payee be a venue's contract, the networks the estate may use. What it
 * makes is what it always makes: a payee whose address stands `proposed`,
 * which is sent for approval and approved on the Payees page under the
 * estate's charter. Nothing is approved here and nothing is shortened.
 *
 * WHERE THE ROAD REFUSES, ITS OWN REFUSAL IS THE ANSWER, in its own code and
 * sentence. Nothing of the person's session is read or kept by this function:
 * the two headers are handed on as they came.
 */
export function proposeOnThePayeesRoad(app: FastifyInstance, request: FastifyRequest): ProposeOnThePayeesRoad {
  return async (proposal) => {
    const token = request.headers['x-csrf-token'];
    /* THE TURN'S LOOK ON THE REGISTER GOES WITH THE REQUEST, TO BE MADE AGAIN WHERE THE PAYEE IS WRITTEN (the security
     * reading of pull request 191, finding 2). The payees' road is told that the request in its hands is this asking
     * as it is told a request is the press of an external wallet: by a ticket opened in this process's memory for
     * this one proposal, redeemed once, and good only for this estate, this person and this one address
     * (`services/externalwalletpress.ts`, used as it stands). The road then calls the look at the head of the
     * transaction that writes the proposal, with the address held there for the estate; where the look refuses,
     * nothing is written and the refusal is the road's answer, as every refusal of that road is. THIS ASKING WRITES NO
     * MARK: where an address came from is the origin's own row, written by the turn. A proposal handed with no look
     * is asked as it always was, and no header a person sent is carried: the two above are all that is. */
    const again = proposal.lookedAgain;
    const opened = again
      ? openExternalWalletPress({
          workspaceId: again.estateId,
          credentialId: again.credentialId,
          network: proposal.chain,
          address: proposal.address,
          before: again.look,
          written: async () => undefined,
        })
      : null;
    let answer;
    try {
      answer = await app.inject({
        method: 'POST',
        url: '/v1/payees',
        headers: {
          'content-type': 'application/json',
          ...(typeof request.headers.cookie === 'string' ? { cookie: request.headers.cookie } : {}),
          ...(typeof token === 'string' ? { 'x-csrf-token': token } : {}),
          ...(opened ? { [EXTERNAL_WALLET_PRESS_HEADER]: opened.ticket } : {}),
        },
        payload: {
          displayName: proposal.displayName,
          ...(proposal.asset === null ? {} : { defaultAsset: proposal.asset }),
          defaultChain: proposal.chain,
          references: proposal.references,
          addresses: [{ chain: proposal.chain, address: proposal.address }],
        },
      });
    } finally {
      // No ticket outlives its asking, whatever the road answered.
      opened?.close();
    }
    let body: unknown = null;
    try {
      body = answer.json();
    } catch {
      body = null;
    }
    const said = body as { payee?: { id?: unknown; addresses?: Array<{ id?: unknown }> }; error?: { code?: unknown; message?: unknown } } | null;
    const payeeId = said?.payee?.id;
    const payeeAddressId = said?.payee?.addresses?.[0]?.id;
    if (answer.statusCode === 201 && typeof payeeId === 'string' && typeof payeeAddressId === 'string') return { payeeId, payeeAddressId };
    // THE ROAD'S OWN REFUSAL, as it gave it.
    const refused = said?.error;
    if (refused && typeof refused.code === 'string' && isRefusalCode(refused.code) && typeof refused.message === 'string') {
      throw new RefusalError(refused as Refusal);
    }
    // (The reading of pull request 187 at 0770f344, finding 6; Spec AER360-CONNECT-5) NEITHER A PAYEE NOR A REFUSAL. As
    // this stood it ended "so nothing was put forward", which this function cannot know: the road may have made the
    // payee and failed after. The turn that asked reads the payees' register to learn it (`standingWithNoOrigin`).
    throw RefusalError.of('INTERNAL_ERROR', { detail: { cause: 'the payees’ own road gave an answer that was neither a payee nor a refusal; whether it made a payee is read from the payees’ register, and not from that answer' } });
  };
}

/** What one approval names: the signer, and the connection he is approving. */
interface ConnectionPress {
  signer: ChangeSigner;
  row: ConnectionRow;
}

/**
 * ─── THE ROAD A CONNECTION WALKS TO BE AGREED, IN ONE PLACE ─────────────────
 * (Spec AER360-CONNECT-3)
 *
 * A connection between two estates is agreed, on each side, "on the road
 * connections already walk for adding one, by the same functions and with no
 * second quorum". So the four steps of that road, which stood inside the
 * roads of a connection to a provider, stand here as four functions, and
 * both kinds of connection walk them: the guard of the whole estate, who may
 * sign, the challenge, and the verifying of the passkey's answer. Nothing of
 * any of them changed in the moving; the suites of a connection to a
 * provider hold them as they held them.
 */

/** What one approval of a change to an estate's connections names: the signer, and the digest of the change. */
export interface ConnectionChangePress {
  signer: ChangeSigner;
  digest: string;
}

/**
 * THE WHOLE ESTATE, OR ONE SENTENCE. The guard is the registers' own; the
 * register named is `balances`, which is what a connection shows. A withheld
 * read is recorded as that guard records every one.
 */
export function wholeEstateGuard(ctx: AppContext): (caller: ScopedCaller) => Promise<void> {
  return async (caller) => {
    if (await mayDrawRegister(ctx, caller, 'balances', CONNECTIONS_SURFACE)) return;
    // IN ITS OWN CODE (Spec AER360-CONNECT-2). As built it was answered as an
    // internal affair that is not shared, which is another refusal's name.
    throw RefusalError.of('CONNECTIONS_WHOLE_ESTATE', {
      message: CONNECTIONS_READ_AT_THE_ROOT,
      detail: { cause: CONNECTIONS_READ_AT_THE_ROOT, level: String(caller.sight.standing.level) },
      provenance: { source: 'visibility_standings' },
    });
  };
}

/**
 * WHO MAY APPROVE A CHANGE TO AN ESTATE'S CONNECTIONS, judged the same at
 * both steps and BEFORE a challenge is issued, so nobody is asked for a
 * touch he could not use: that he may sign a change, under the one ceremony
 * a connection is added under; that he sees the whole estate; that the
 * change is this estate's and waits (`change` finds it, and refuses where it
 * is not); and that the one shared decision (`services/approvallaw.ts`,
 * asked with this change's own facts) lets his signature be one of the eyes.
 */
export async function admitConnectionSigner(
  ctx: AppContext,
  request: FastifyRequest,
  change: (workspaceId: string) => Promise<{ digest: string; askedByCredentialId: string }>,
): Promise<ConnectionChangePress> {
  const signer = await requireChangeSigner(ctx, request, ADD_A_CONNECTION, { mutating: true });
  const sight = await sightFor(ctx.db, {
    workspaceId: signer.workspace.id,
    credentialId: signer.session.credentialId,
  });
  await wholeEstateGuard(ctx)({ ...signer, sight });
  const found = await change(signer.workspace.id);
  const { verdict, facts } = await changeSignatureVerdict(
    ctx,
    signer.workspace,
    signer.governance,
    { proposerCredentialId: found.askedByCredentialId, signerCredentialId: signer.session.credentialId },
    signer.eligibleApproverCredentialIds,
  );
  if (!verdict.may) throw changeSignatureRefusal(verdict.because, facts, ADD_A_CONNECTION);
  return { signer, digest: found.digest };
}

const stepupSecretOf = (ctx: AppContext): string => ctx.config.STEPUP_HMAC_SECRET ?? 'development-stepup-secret';
const webauthnConfigOf = (ctx: AppContext) => ({ rpID: ctx.config.RP_ID, origin: ctx.config.ORIGIN, rpName: 'AER 360' });

/**
 * APPROVE, step one: the challenge, bound to the change's digest, this
 * approver and this ceremony. The two steps are written as the change
 * ceremonies of `routes/visibility.ts` and `routes/agents.ts` write theirs.
 */
export async function connectionSignOptions(ctx: AppContext, press: ConnectionChangePress) {
  const issuedAtMs = Date.now();
  const challenge = deriveChallenge(stepupSecretOf(ctx), {
    setDigest: `${press.digest}:${issuedAtMs}`,
    credentialId: press.signer.session.credentialId,
    purpose: ADD_A_CONNECTION,
  });
  const options = await buildAuthenticationOptions(webauthnConfigOf(ctx), challenge);
  const own = await ctx.db
    .select()
    .from(webauthnCredentials)
    .where(eq(webauthnCredentials.credentialId, press.signer.session.credentialId));
  options.allowCredentials = own
    .filter((r) => r.workspaceId === press.signer.workspace.id)
    .map((r) => ({ id: r.webauthnId, type: 'public-key' as const, transports: r.transports as never }));
  return { options, issuedAtMs, digest: press.digest };
}

/**
 * APPROVE, step two: the assertion is verified against the digest as it
 * stands now, by the signing credential's own passkey of this estate. Only
 * where this returns is an approval recorded, by the caller.
 */
export async function verifyConnectionSignature(ctx: AppContext, press: ConnectionChangePress, requestBody: unknown): Promise<void> {
  const body = signBody.parse(requestBody);
  assertFresh(new Date(body.issuedAtMs));
  const expectedChallenge = deriveChallenge(stepupSecretOf(ctx), {
    setDigest: `${press.digest}:${body.issuedAtMs}`,
    credentialId: press.signer.session.credentialId,
    purpose: ADD_A_CONNECTION,
  });
  const response = body.response as unknown as AuthenticationResponseJSON;
  if (!response || typeof response.id !== 'string' || response.id.length === 0) {
    throw RefusalError.of('STEP_UP_INVALID', { detail: { cause: 'assertion carried no credential id' } });
  }
  const [stored] = await ctx.db
    .select()
    .from(webauthnCredentials)
    .where(eq(webauthnCredentials.webauthnId, response.id));
  if (
    !stored ||
    stored.workspaceId !== press.signer.workspace.id ||
    stored.credentialId !== press.signer.session.credentialId
  ) {
    throw RefusalError.of('STEP_UP_INVALID', {
      detail: { cause: 'the asserting passkey is not the signing credential' },
    });
  }
  const verification = await verifyAuthentication(webauthnConfigOf(ctx), response, expectedChallenge, {
    webauthnId: stored.webauthnId,
    publicKey: stored.publicKey,
    signCount: stored.signCount,
    transports: stored.transports as string[],
  });
  await ctx.db
    .update(webauthnCredentials)
    .set({ signCount: verification.newCounter, lastAuthAtMs: BigInt(body.issuedAtMs) })
    .where(eq(webauthnCredentials.id, stored.id));
}

/** The ceremony both kinds of connection are added under: its name, for the road of a connection between estates. */
export const CONNECTION_CHANGE_CEREMONY: ChangeCeremony = ADD_A_CONNECTION;

export async function registerConnectionRoutes(app: FastifyInstance, ctx: AppContext): Promise<void> {
  const requireWholeEstate = wholeEstateGuard(ctx);

  app.get('/v1/connections', async (request): Promise<ConnectionsView> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    await requireWholeEstate(caller);
    const connections = await listConnections(ctx, caller.workspace.id);
    return {
      kinds: await connectionKindsView(ctx),
      connections,
      // THE CEILING, AS THE PAGE IS TOLD IT (Spec AER360-LOWS-1): the
      // deployment's figure and the room left; and the one sentence where
      // the setting is not set, or the estate is at its ceiling. What stands
      // is listed above either way.
      // (Spec AER360-CONNECT-3) WHAT THE ESTATE HOLDS IS BOTH KINDS: a
      // connection between estates counts toward the same setting as a
      // connection to a provider. As built this was the length of the list
      // above, which was every connection there was.
      ...connectionsCeilingView(ctx, await connectionsHeld(ctx.db, caller.workspace.id)),
      // THE ADDRESSES PUT FORWARD AS PAYEES FROM THIS ESTATE'S CONNECTIONS
      // (Spec AER360-CONNECT-3), of both kinds, newest first, each with how
      // its payee stands today and where it came from.
      putForward: [...(await addressesPutForward(ctx, caller.workspace.id)), ...(await estateAddressesPutForward(ctx, caller.workspace.id))].sort((a, b) =>
        b.putForwardAt.localeCompare(a.putForwardAt),
      ),
      // THE PAGE'S SECOND PART: this estate's connections with other estates.
      betweenEstates: await estateConnectionsView(ctx, { id: caller.workspace.id, realm: caller.workspace.realm }),
    };
  });

  app.post('/v1/connections', async (request): Promise<ConnectionChangeView> => {
    const caller = await requireScopedCaller(ctx, request, 'author', { mutating: true });
    await requireWholeEstate(caller);
    // THE CHARTER'S NUMBER, AND THE REQUEST'S REFUSED, before anything is read.
    assertQuorumNotRequested(request.body, ADD_A_CONNECTION);
    const body = askBody.parse(request.body);
    const governance = await changeGovernanceFor(ctx, caller.workspace, ADD_A_CONNECTION);
    const connection = await askConnection(ctx, {
      workspaceId: caller.workspace.id,
      credentialId: caller.session.credentialId,
      kind: body.kind,
      providerId: body.providerId,
      name: body.name,
      supplied: body.supplied,
      approvalsRequired: governance.approvalsRequired,
      quorum: { source: governance.source, question: governance.question },
    });
    return { connection };
  });

  /**
   * WHO MAY APPROVE THIS CONNECTION, judged the same at both steps and BEFORE
   * a challenge is issued, so nobody is asked for a touch he could not use:
   * that he may sign a change, that he sees the whole estate, that the
   * connection is this estate's and waits, and that the one shared decision
   * (`services/approvallaw.ts`, asked with this change's own facts) lets his
   * signature be one of the eyes.
   */
  const admit = async (request: FastifyRequest): Promise<ConnectionPress & ConnectionChangePress> => {
    let row: ConnectionRow | null = null;
    const press = await admitConnectionSigner(ctx, request, async (workspaceId) => {
      row = await ownConnection(ctx.db, workspaceId, connectionParams.parse(request.params).id);
      return { digest: row.changeDigest, askedByCredentialId: row.askedByCredentialId };
    });
    return { ...press, row: row! };
  };

  /** APPROVE, step one: the challenge, bound to this connection's digest, this approver and this ceremony (`connectionSignOptions`). */
  app.post('/v1/connections/:id/sign/options', async (request) => connectionSignOptions(ctx, await admit(request)));

  /**
   * APPROVE, step two: the assertion is verified against the digest as it
   * stands now, by the signing credential's own passkey of this estate
   * (`verifyConnectionSignature`), and only then is the approval recorded.
   * The approval that meets the charter's number makes the connection.
   */
  app.post('/v1/connections/:id/sign', async (request): Promise<ConnectionChangeView> => {
    const press = await admit(request);
    await verifyConnectionSignature(ctx, press, request.body);
    return {
      connection: await approveConnection(ctx, {
        workspaceId: press.signer.workspace.id,
        id: press.row.id,
        credentialId: press.signer.session.credentialId,
      }),
    };
  });

  /**
   * WHERE ONE ASSET ON ONE NETWORK IS SENT TO REACH THE ACCOUNT (Spec
   * AER360-CONNECT-3): the address is read from the provider under the sealed
   * key, at this moment, and judged. TO ASK: `author`, who may prepare a
   * payee in this house, and who sees the whole estate. The asking reaches a
   * provider and writes a row of the trail, so it is a write of this API and
   * carries the session's own token. A read that gave no address that may be
   * paid to is an answer, said by how it ended, and not a refusal.
   */
  app.post('/v1/connections/:id/deposit-address', async (request): Promise<ConnectionDepositAddressView> => {
    const caller = await requireScopedCaller(ctx, request, 'author', { mutating: true });
    await requireWholeEstate(caller);
    const body = addressBody.parse(request.body);
    return readDepositAddress(ctx, {
      estate: { id: caller.workspace.id, realm: caller.workspace.realm },
      connectionId: connectionParams.parse(request.params).id,
      credentialId: caller.session.credentialId,
      asset: body.asset,
      chain: body.chain,
    });
  });

  /**
   * PUT THE ADDRESS FORWARD AS A PAYEE, one press. It is read again, and the
   * proposal is made only where the provider still answers the address the
   * person was shown. The proposal is the payees' own road's, as the person
   * who pressed (`proposeOnThePayeesRoad`): it approves nothing.
   */
  app.post('/v1/connections/:id/deposit-address/put-forward', async (request, reply): Promise<ConnectionAddressPutForwardView | PutForwardNotSettledView> => {
    const caller = await requireScopedCaller(ctx, request, 'author', { mutating: true });
    await requireWholeEstate(caller);
    const body = putForwardBody.parse(request.body);
    const answer = await putDepositAddressForward(ctx, {
      estate: { id: caller.workspace.id, realm: caller.workspace.realm },
      connectionId: connectionParams.parse(request.params).id,
      credentialId: caller.session.credentialId,
      asset: body.asset,
      chain: body.chain,
      addressShown: body.address,
      propose: proposeOnThePayeesRoad(app, request),
    });
    // (The reading of pull request 187 at 0770f344, finding 6; Spec AER360-CONNECT-5) A PUTTING FORWARD THAT IS NOT YET
    // SETTLED IS ANSWERED AS A THING ACCEPTED AND NOT FINISHED, in the sentence that says which it is. As this stood it
    // was a refusal under the 429 of "nothing was changed, press again", where something may have been changed.
    if (isPutForwardNotSettled(answer)) void reply.code(PUT_FORWARD_NOT_SETTLED_STATUS);
    return answer;
  });

  app.post('/v1/connections/:id/remove', async (request): Promise<{ removed: true }> => {
    const caller = await requireScopedCaller(ctx, request, 'author', { mutating: true });
    await requireWholeEstate(caller);
    await removeConnection(ctx, {
      workspaceId: caller.workspace.id,
      id: connectionParams.parse(request.params).id,
      credentialId: caller.session.credentialId,
    });
    return { removed: true };
  });
}
