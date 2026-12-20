/**
 * A CONNECTION BETWEEN TWO ESTATES OF AER 360 (Spec AER360-CONNECT-3, group
 * 2) — the roads.
 *
 *   POST /v1/estate-connections                                   one person opens a connection; the word is answered once
 *   POST /v1/estate-connections/enter                             one person enters a word another estate opened
 *   POST /v1/estate-connections/{id}/sign/options                 the digest-bound challenge, for the approver's own passkey
 *   POST /v1/estate-connections/{id}/sign                         one approval of this estate's own side
 *   POST /v1/estate-connections/{id}/withdraw                     the estate that opened withdraws its word before it is used
 *   POST /v1/estate-connections/{id}/end                          either side ends it, at once and alone
 *   POST /v1/estate-connections/{id}/addresses                    this estate gives one of its own receiving addresses
 *   POST /v1/estate-connections/{id}/addresses/{a}/take-back      and takes one back
 *   POST /v1/estate-connections/{id}/addresses/{a}/put-forward    an address the other estate gave, put forward as a payee
 *
 * What stands is read with the estate's other connections, by `GET
 * /v1/connections` (`routes/connections.ts`).
 *
 * ─── NO ROAD HERE ANSWERS WHETHER AN ESTATE EXISTS, AND NONE LISTS ONE ──────
 *
 * There is no read of estates, no search, and no parameter that names one.
 * Every `{id}` is the id of THIS estate's own side; another estate's is
 * answered as one that never was. A wrong word is answered in one code and
 * one sentence, whatever was wrong with it. The other estate's name is in an
 * answer only where both have agreed.
 *
 * ─── WHO MAY STAND AT THEM ──────────────────────────────────────────────────
 *
 * As at the roads of a connection to a provider, and by their own guards: a
 * person who sees the whole estate; `author` to open, to enter, to withdraw,
 * to end, to give, to take back and to put forward; and to approve, who may
 * sign a change (`admitConnectionSigner`).
 *
 * ─── EACH SIDE AGREES UNDER ITS OWN CHARTER, ON THE ROAD CONNECTIONS WALK ───
 *
 * How many must approve is read from the estate's change governance by the
 * repository's one quorum for a change, under the ceremony a connection is
 * added under, and a request that sends a number of its own is refused. The
 * approver is admitted, challenged and verified by the four functions the
 * roads of a connection to a provider use (`routes/connections.ts`). There
 * is no second quorum and no second ceremony.
 */
import { z } from 'zod';
import type { FastifyInstance } from 'fastify';
import { isPutForwardNotSettled, type EstateAddressPutForwardView, type EstateConnectionChangeView, type EstateConnectionOpenedView, type PutForwardNotSettledView } from '@aeraccounts/shared';
import type { AppContext } from '../context.js';
import { assertQuorumNotRequested, changeGovernanceFor } from '../services/changequorum.js';
import { PUT_FORWARD_NOT_SETTLED_STATUS } from '../services/connections.js';
import {
  ESTATE_WORD_MAX,
  approveEstateConnection,
  assertMayBeApproved,
  endEstateConnection,
  enterEstateConnection,
  giveEstateAddress,
  openEstateConnection,
  ownEstateConnection,
  putEstateAddressForward,
  takeBackEstateAddress,
  withdrawEstateWord,
} from '../services/estateconnections.js';
import {
  CONNECTION_CHANGE_CEREMONY,
  admitConnectionSigner,
  connectionSignOptions,
  proposeOnThePayeesRoad,
  verifyConnectionSignature,
  wholeEstateGuard,
} from './connections.js';
import { requireScopedCaller } from './guards.js';

/** A name is judged by the service, in its own sentence; bounded here only so that a body of any size is not read as one. */
const openBody = z.object({ name: z.string().max(400) });
const enterBody = z.object({ word: z.string().max(ESTATE_WORD_MAX * 2), name: z.string().max(400) });
const giveBody = z.object({ chain: z.string().min(1).max(64), address: z.string().min(1).max(200) });
const sideParams = z.object({ id: z.string().uuid() });
const addressParams = z.object({ id: z.string().uuid(), addressId: z.string().uuid() });

export async function registerEstateConnectionRoutes(app: FastifyInstance, ctx: AppContext): Promise<void> {
  const requireWholeEstate = wholeEstateGuard(ctx);

  /** A person who may prepare a change and sees the whole estate, on a write of this API. */
  const author = async (request: Parameters<typeof requireScopedCaller>[1]) => {
    const caller = await requireScopedCaller(ctx, request, 'author', { mutating: true });
    await requireWholeEstate(caller);
    return caller;
  };

  app.post('/v1/estate-connections', async (request): Promise<EstateConnectionOpenedView> => {
    const caller = await author(request);
    // THE CHARTER'S NUMBER, AND THE REQUEST'S REFUSED, before anything is read.
    assertQuorumNotRequested(request.body, CONNECTION_CHANGE_CEREMONY);
    const body = openBody.parse(request.body);
    const governance = await changeGovernanceFor(ctx, caller.workspace, CONNECTION_CHANGE_CEREMONY);
    return openEstateConnection(ctx, {
      workspaceId: caller.workspace.id,
      credentialId: caller.session.credentialId,
      name: body.name,
      approvalsRequired: governance.approvalsRequired,
      quorum: { source: governance.source, question: governance.question },
    });
  });

  app.post('/v1/estate-connections/enter', async (request): Promise<EstateConnectionChangeView> => {
    const caller = await author(request);
    assertQuorumNotRequested(request.body, CONNECTION_CHANGE_CEREMONY);
    const body = enterBody.parse(request.body);
    const governance = await changeGovernanceFor(ctx, caller.workspace, CONNECTION_CHANGE_CEREMONY);
    return {
      connection: await enterEstateConnection(ctx, {
        workspaceId: caller.workspace.id,
        credentialId: caller.session.credentialId,
        word: body.word,
        name: body.name,
        approvalsRequired: governance.approvalsRequired,
        quorum: { source: governance.source, question: governance.question },
      }),
    };
  });

  /** WHO MAY APPROVE THIS ESTATE'S OWN SIDE: admitted as an approver of a connection to a provider is, by the same function. */
  const admit = (request: Parameters<typeof admitConnectionSigner>[1]) =>
    admitConnectionSigner(ctx, request, async (workspaceId) => {
      const side = await ownEstateConnection(ctx.db, workspaceId, sideParams.parse(request.params).id);
      // THE SIDE THAT OPENED IS ASKED FOR ITS APPROVAL ONLY ONCE ITS WORD HAS BEEN ENTERED (the security reading of
      // pull request 187, finding 2): judged here, before a challenge is issued, so nobody is asked for a touch he
      // could not use; and again by the service with the rows held.
      assertMayBeApproved(side);
      return { digest: side.changeDigest, askedByCredentialId: side.askedByCredentialId };
    });

  app.post('/v1/estate-connections/:id/sign/options', async (request) => connectionSignOptions(ctx, await admit(request)));

  app.post('/v1/estate-connections/:id/sign', async (request): Promise<EstateConnectionChangeView> => {
    const press = await admit(request);
    await verifyConnectionSignature(ctx, press, request.body);
    return {
      connection: await approveEstateConnection(ctx, {
        workspaceId: press.signer.workspace.id,
        id: sideParams.parse(request.params).id,
        credentialId: press.signer.session.credentialId,
      }),
    };
  });

  app.post('/v1/estate-connections/:id/withdraw', async (request): Promise<EstateConnectionChangeView> => {
    const caller = await author(request);
    return { connection: await withdrawEstateWord(ctx, { workspaceId: caller.workspace.id, id: sideParams.parse(request.params).id, credentialId: caller.session.credentialId }) };
  });

  app.post('/v1/estate-connections/:id/end', async (request): Promise<EstateConnectionChangeView> => {
    const caller = await author(request);
    return { connection: await endEstateConnection(ctx, { workspaceId: caller.workspace.id, id: sideParams.parse(request.params).id, credentialId: caller.session.credentialId }) };
  });

  app.post('/v1/estate-connections/:id/addresses', async (request): Promise<EstateConnectionChangeView> => {
    const caller = await author(request);
    const body = giveBody.parse(request.body);
    return {
      connection: await giveEstateAddress(ctx, {
        workspaceId: caller.workspace.id,
        id: sideParams.parse(request.params).id,
        credentialId: caller.session.credentialId,
        chain: body.chain,
        address: body.address,
      }),
    };
  });

  app.post('/v1/estate-connections/:id/addresses/:addressId/take-back', async (request): Promise<EstateConnectionChangeView> => {
    const caller = await author(request);
    const { id, addressId } = addressParams.parse(request.params);
    return { connection: await takeBackEstateAddress(ctx, { workspaceId: caller.workspace.id, id, addressId, credentialId: caller.session.credentialId }) };
  });

  /**
   * AN ADDRESS THE OTHER ESTATE GAVE, PUT FORWARD AS A PAYEE: one press, an
   * ordinary proposal by the payees' own road, asked in the one place it is
   * asked (`proposeOnThePayeesRoad`), as the person who pressed. It approves
   * nothing.
   */
  app.post('/v1/estate-connections/:id/addresses/:addressId/put-forward', async (request, reply): Promise<EstateAddressPutForwardView | PutForwardNotSettledView> => {
    const caller = await author(request);
    const { id, addressId } = addressParams.parse(request.params);
    const answer = await putEstateAddressForward(ctx, {
      estate: { id: caller.workspace.id, realm: caller.workspace.realm },
      id,
      addressId,
      credentialId: caller.session.credentialId,
      propose: proposeOnThePayeesRoad(app, request),
    });
    // (The reading of pull request 187 at 0770f344, finding 6; Spec AER360-CONNECT-5) A PUTTING FORWARD THAT IS NOT YET
    // SETTLED IS ANSWERED AS A THING ACCEPTED AND NOT FINISHED, in the sentence that says which it is, and never as a
    // refusal: as the road of a provider's deposit address answers it.
    if (isPutForwardNotSettled(answer)) void reply.code(PUT_FORWARD_NOT_SETTLED_STATUS);
    return answer;
  });
}
