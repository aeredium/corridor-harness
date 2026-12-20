/**
 * THE REGISTER OF EXTERNAL WALLETS — ITS ROADS (Spec AER360-EXT-1).
 *
 *   GET  /v1/external-wallets              the wallets standing, the networks offered, and whether
 *                                          the register is open on this deployment
 *   POST /v1/external-wallets              add one: the network, the address and the name
 *   POST /v1/external-wallets/:id/remove   remove one
 *   POST /v1/external-wallets/:id/proof/message   ask for a message to sign (Spec AER360-EXT-3)
 *   POST /v1/external-wallets/:id/proof           bring the signature, and nothing else
 *   POST /v1/external-wallets/:id/payee           put it forward as a payee, by the payees' own road
 *   GET  /v1/external-wallets/:id/movements       its own page: what arrived and what left, as it was read
 *
 * An external wallet is a wallet the estate does not hold the key of. AER 360
 * reads it and can never pay from it. The register has two acts and no other,
 * adding one and removing one; since Spec AER360-EXT-3 a person may also
 * prove that the estate controls one, by a message the wallet's own key signs.
 * NO ROAD HERE TAKES A KEY.
 *
 * WHOSE EYES. External wallets are the whole estate's: there is no place for
 * one under a holder, a department or a person's narrowed sight. So every road
 * here is for a member who may see the WHOLE estate (`seesEverything`), and a
 * person whose sight is narrowed to a part of it is refused in one sentence
 * that says nothing of whether any exist. The withheld read is recorded as
 * every withheld read is (`recordSightRefusal`). Reading takes `viewer`, which
 * every standing of the estate's own people implies.
 *
 * WHOSE HAND. The author's or the approver's role, signed in. A viewer and a
 * lending wallet's client are refused by the refusal those meet on every
 * write (`requireCaller`). `mutating: true` on both acts, which is what runs
 * the CSRF check. ONE PERSON'S ACT IS ENOUGH for each: it moves no money,
 * gives nobody a right to pay, and changes no figure of the estate's own
 * wallets; the charter was never asked how many people must approve an act
 * of this kind, and nothing is invented in that blank.
 *
 * THE ORDER IS THE FAIL-CLOSED ORDER: the session, the estate, the role, the
 * sight, and only then the request.
 */
import { z } from 'zod';
import type { FastifyInstance } from 'fastify';
import { sql } from 'drizzle-orm';
import {
  REFUSAL_CODES,
  REFUSAL_MESSAGES,
  RefusalError,
  TIME_ZONE_HEADER,
  externalWalletAlreadyPayeeSaid,
  externalWalletPutForwardDoneSaid,
  proofDay,
  realmOf,
  type ExternalWalletMovementsView,
  type ExternalWalletPayeeView,
  type ExternalWalletsView,
  type WorkspaceRole,
} from '@aeraccounts/shared';
import { readExternalWalletMovementsView } from '../services/externalwalletmovements.js';
import type { AppContext } from '../context.js';
import { EXTERNAL_WALLET_PRESS_HEADER, openExternalWalletPress } from '../services/externalwalletpress.js';
import { askForProofMessage, bringProof, newestProofs, type NowOwnWithin } from '../services/externalwalletproof.js';
import {
  WHOLE_ESTATE_SENTENCE,
  addExternalWallet,
  nowTheEstatesOwn,
  payeeStandings,
  readExternalWallets,
  recordPutForward,
  recordPutForwardMark,
  removeExternalWallet,
  standingExternalWallet,
} from '../services/externalwallets.js';
import { recordSightRefusal, seesEverything } from '../services/visibility.js';
import { requireScopedCaller, type ScopedCaller } from './guards.js';

/** The surface a withheld read or act of this register is recorded under. */
export const EXTERNAL_WALLETS_SURFACE = 'external_wallets';

/** The roles whose own act adds or removes an external wallet. */
const MAY_CHANGE: readonly WorkspaceRole[] = ['author', 'approver'];

/**
 * The standing the payees' own road asks of a person who proposes a payee's
 * address (Spec AER360-EXT-3, group 2). It tells the page whether to offer
 * the press, and it is asked at the press's own door (the security reading
 * of pull request 185, finding 2: as first built it was read only for the
 * page, and the press was judged by the payees' road alone, after this road
 * had looked the wallet up and taken its lock). The payees' road judges it
 * again when it is asked.
 */
const MAY_PROPOSE: WorkspaceRole = 'author';

/**
 * The three things an addition states. Bounded here only so that a body of
 * any size is not read as one: the network's, the address's and the name's own
 * judgments are the register's, each in its own sentence.
 */
/**
 * (Spec AER360-EXT-3) The bound is one for the three, and wide enough that
 * the longest recovery phrase and a key file's list of numbers reach the
 * register's first judgment, which refuses a key in plain words and keeps
 * nothing of it (`refuseAKey`). A narrower bound answered such a thing as a
 * string too long, which says nothing a person can act on.
 *
 * (The security reading of pull request 185, finding 7) The reading asked
 * that the network's bound stay narrow, since what passes the refusal of a
 * key goes on to judgments that said a value back. The bound is kept wide,
 * for the reason above: a phrase pasted into the wrong box is told that it
 * is a phrase. What the reading feared is closed where it was: no judgment
 * of these three fields says back what it was handed, the network's among
 * them, and a body past this bound is refused by the schema, which names
 * the field and its length and never its content.
 */
const FIELD_BOUND = 1000;
const addBody = z.object({
  network: z.string().max(FIELD_BOUND),
  address: z.string().max(FIELD_BOUND),
  name: z.string().max(FIELD_BOUND),
});

/** What a proof brings: the signature alone. Bounded as every field here is; its form is the proof's own judgment. */
const proofBody = z.object({ signature: z.string().max(FIELD_BOUND) });

export async function registerExternalWalletRoutes(app: FastifyInstance, ctx: AppContext): Promise<void> {
  /** External wallets are the whole estate's: a person of narrowed sight is refused, and told nothing of them. */
  const assertWholeEstate = async (caller: ScopedCaller): Promise<void> => {
    if (seesEverything(caller.sight)) return;
    await recordSightRefusal(ctx.db, {
      workspaceId: caller.workspace.id,
      credentialId: caller.session.credentialId,
      surface: EXTERNAL_WALLETS_SURFACE,
      standing: caller.sight.standing,
      grant: caller.sight.grant,
      withheld: 'the whole surface',
    });
    throw RefusalError.of('EXTERNAL_WALLETS_WHOLE_ESTATE', {
      message: WHOLE_ESTATE_SENTENCE,
      detail: { cause: WHOLE_ESTATE_SENTENCE },
      provenance: { source: 'visibility_standings' },
    });
  };

  const read = (caller: ScopedCaller): Promise<ExternalWalletsView> =>
    readExternalWallets(ctx, {
      workspaceId: caller.workspace.id,
      realm: realmOf(caller.workspace.realm),
      mayChange: MAY_CHANGE.some((role) => caller.session.roles.includes(role)),
      // The standing the payees' own road asks of a person who proposes an address (`routes/payees.ts`).
      mayPropose: caller.session.roles.includes(MAY_PROPOSE),
    });

  app.get('/v1/external-wallets', async (request): Promise<ExternalWalletsView> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    await assertWholeEstate(caller);
    return read(caller);
  });

  /**
   * AN EXTERNAL WALLET'S OWN PAGE (Spec AER360-EXT-3, group 3): its movements
   * as they were read, newest first, and everything that was not read, each
   * stretch with its reason. For a member who may see the whole estate, a
   * viewer among them. It reads the record and no chain: nothing is read on
   * demand.
   */
  app.get('/v1/external-wallets/:id/movements', async (request): Promise<ExternalWalletMovementsView> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    await assertWholeEstate(caller);
    const { id } = z.object({ id: z.string().max(100) }).parse(request.params);
    // (The security reading of pull request 185, finding 4) THE PAGE ASKED FOR: the newest, or the one a cursor names.
    // Bounded as the Incoming transfers page's is; its form is the read's own judgment.
    const { cursor } = z.object({ cursor: z.string().max(600).optional() }).parse(request.query);
    return readExternalWalletMovementsView(ctx, { workspaceId: caller.workspace.id, id, ...(cursor === undefined ? {} : { cursor }) });
  });

  app.post('/v1/external-wallets', async (request): Promise<ExternalWalletsView> => {
    const caller = await requireScopedCaller(ctx, request, MAY_CHANGE, { mutating: true });
    await assertWholeEstate(caller);
    const body = addBody.parse(request.body);
    await addExternalWallet(ctx, {
      workspaceId: caller.workspace.id,
      network: body.network,
      address: body.address,
      name: body.name,
      actor: { credentialId: caller.session.credentialId },
    });
    return read(caller);
  });

  app.post('/v1/external-wallets/:id/remove', async (request): Promise<ExternalWalletsView> => {
    const caller = await requireScopedCaller(ctx, request, MAY_CHANGE, { mutating: true });
    await assertWholeEstate(caller);
    const { id } = z.object({ id: z.string().max(100) }).parse(request.params);
    await removeExternalWallet(ctx, {
      workspaceId: caller.workspace.id,
      id,
      actor: { credentialId: caller.session.credentialId },
    });
    return read(caller);
  });

  /**
   * PUT ONE FORWARD AS A PAYEE (Spec AER360-EXT-3, group 2). ONE PRESS, WHICH
   * MAKES AN ORDINARY PROPOSAL ON THE PAYEES' OWN ROAD.
   *
   * THIS IS THE ONE PLACE THAT ROAD IS ASKED, AND IT IS ASKED AS ANY PERSON
   * ASKS IT: the request `POST /v1/payees`, with the presser's own session,
   * handed to this application's own router (`app.inject`), so that it meets
   * that road's own door to the last judgment, in that road's own order: who
   * may propose, the form of the address, the charter's word on the network
   * and on a venue's contract. No rule of the payees is restated here, so
   * none can come to differ here; and what that road refuses is said as that
   * road said it, under its own code and status.
   *
   * BEING REGISTERED, OR PROVEN, APPROVES NOTHING AND SHORTENS NOTHING. The
   * address is written as that road writes any: PROPOSED. Sending it for
   * approval and approving it are the Payees page's own presses, under the
   * estate's charter and its count.
   *
   * WHAT THE PROPOSAL CARRIES, AND WHERE THE MARK IS (the security reading of
   * pull request 185, finding 1). As first built, the payee's NAME said that
   * the address was "this estate's own external wallet" and how its proof
   * stood, and its label and references the same. Those are fields any
   * person who may propose a payee can type by hand, for any address, so a
   * hand-written proposal read to the letter as a genuine one. NOW THE
   * PAYEE IS PROPOSED UNDER THE WALLET'S OWN NAME AND CARRIES NOTHING ELSE,
   * and what the address is stands in a record only this press writes
   * (`external_wallet_put_forwards`): which address, from which wallet,
   * which proof stood, who pressed and when. It is written inside the
   * transaction in which the payees' road writes the proposal, which knows
   * this request as the press by a ticket no person can produce
   * (`externalwalletpress.ts`). The payees' read says the mark from that
   * record, beside the address, in the server's sentence.
   *
   * WHERE THE ADDRESS IS ALREADY A PAYEE'S THE PRESS SAYS SO AND ADDS
   * NOTHING, and two presses at once cannot both propose it.
   *
   * NO TRANSACTION AND NO LOCK IS HELD ACROSS THE INNER REQUEST (the security
   * reading of pull request 185, finding 2). As first built this road opened
   * a transaction, took the estate's lock in it, and then awaited the whole
   * of `POST /v1/payees`, which does its own work on other connections. Each
   * press at one moment held one connection while it waited for the lock,
   * and the press that held the lock waited for a connection: with as many
   * waiting as the pool holds, which serves every estate, nothing moved.
   * NOW: the standing is read here, plainly, so a press for an address that
   * is already a payee's asks nothing of the payees' road; and THE LOCK IS
   * TAKEN WHERE THE WRITE IS, at the head of the payees' road's own
   * transaction, by the press it redeemed (`before`), which reads the
   * standing again under it. So the lock is held for one short transaction
   * on one connection that waits for no other, and the press that came
   * second finds the address a payee's and is told so. The payees' road has
   * no rule of its own against the same address under two payees, so that
   * second read is what keeps two presses from both proposing it.
   *
   * WHOSE HAND: a person who may propose a payee's address, which is the
   * standing the payees' own road asks (`MAY_PROPOSE`), and who sees the
   * whole estate. ASKED AT THIS ROAD'S OWN DOOR, BEFORE ANYTHING IS LOOKED
   * UP (the same finding): as first built the door asked only that the
   * person be signed in, and who may propose was judged by the inner
   * request, so a viewer reached the row's lookup and the lock. The refusal
   * is the one the payees' road gives, from the same one home
   * (`requireCaller`), and that road judges it again when it is asked.
   */
  app.post('/v1/external-wallets/:id/payee', async (request): Promise<ExternalWalletsView> => {
    const caller = await requireScopedCaller(ctx, request, MAY_PROPOSE, { mutating: true });
    await assertWholeEstate(caller);
    const { id } = z.object({ id: z.string().max(100) }).parse(request.params);
    const workspaceId = caller.workspace.id;
    const row = await standingExternalWallet(ctx.db, workspaceId, id);
    if ((await nowTheEstatesOwn(ctx.db, workspaceId, [row])).has(row.id)) {
      const sentence = REFUSAL_MESSAGES.EXTERNAL_WALLET_NOT_PUT_FORWARD;
      throw RefusalError.of('EXTERNAL_WALLET_NOT_PUT_FORWARD', { message: sentence, detail: { cause: sentence }, provenance: { source: 'external_wallets' } });
    }

    const outcome = await (async (): Promise<{ added: boolean; said: string }> => {
      // READ PLAINLY, in no transaction and under no lock: where the address is already a payee's, nothing more is asked.
      const already = (await payeeStandings(ctx.db, workspaceId, [row])).get(row.id);
      if (already) return { added: false, said: externalWalletAlreadyPayeeSaid(already) };

      const proof = (await newestProofs(ctx.db, [row.id])).get(row.id) ?? null;
      const putForwardAt = new Date();
      // THE PAYEE IS PROPOSED UNDER THE WALLET'S OWN NAME AND NOTHING ELSE (the
      // security reading of pull request 185, finding 1). A name is a
      // person's own words: it carries no mark, and neither does a label or
      // a reference. What the address is and how its proof stood is the
      // press's own record, written below.
      const displayName = row.name;
      // What the trail keeps of how the proof stood, in the trail's own row; no field of the payee carries it.
      const control =
        proof === null
          ? `Not proven when it was put forward, on ${proofDay(putForwardAt)} (UTC).`
          : `Proven on ${proofDay(proof.provenAt)} (UTC), by a signed message.`;

      // THE PAYEES' OWN ROAD, asked as the presser. Their session and nothing more of the request goes with it.
      const carried: Record<string, string> = {};
      for (const name of ['cookie', 'x-csrf-token', TIME_ZONE_HEADER]) {
        // eslint-disable-next-line security/detect-object-injection -- one of three names written above
        const value = request.headers[name];
        // eslint-disable-next-line security/detect-object-injection -- one of three names written above
        if (typeof value === 'string') carried[name] = value;
      }
      // THE PRESS IS OPENED FOR THIS ONE PROPOSAL, and its ticket goes with the
      // inner request and nowhere else (`externalwalletpress.ts`). The payees'
      // road redeems it once, and calls `written` inside the transaction that
      // writes the proposal: the mark and the proposal are one write. A
      // header of that name on the request a person sent is not carried: the
      // three names above are all that is.
      const mark: { written: boolean; overtaken: ExternalWalletPayeeView | null } = { written: false, overtaken: null };
      const opened = openExternalWalletPress({
        workspaceId,
        credentialId: caller.session.credentialId,
        network: row.network,
        address: row.address,
        // AT THE HEAD OF THE PAYEES' ROAD'S OWN TRANSACTION (the security reading of pull request 185, finding 2): the
        // estate's lock, and the standing read again under it. Another press that proposed the address while this one
        // was on its way has written it by now; this one then writes nothing, and says where the address stands.
        // AND SO HAS A PUTTING FORWARD OF THE SAME ADDRESS FROM A CONNECTION (the security reading of pull request 191,
        // finding 2): the payees' road holds the address itself for the estate before it calls this
        // (`holdTheAddressesBeingProposed`), and that road's own second look is made under the same hold. As first
        // joined the two roads looked under two different locks, and one address was proposed twice in one moment.
        before: async (within) => {
          await within.execute(sql`select pg_advisory_xact_lock(hashtextextended(${`external-wallets-payee:${workspaceId}`}, 0))`);
          const standsNow = (await payeeStandings(within, workspaceId, [row])).get(row.id);
          if (!standsNow) return;
          mark.overtaken = standsNow;
          const sentence = externalWalletAlreadyPayeeSaid(standsNow);
          throw RefusalError.of('EXTERNAL_WALLET_NOT_PUT_FORWARD', { message: sentence, detail: { outcome: 'already', cause: sentence }, provenance: { source: 'payees' } });
        },
        written: async (within, proposal) => {
          await recordPutForwardMark(within, { workspaceId, row, payeeId: proposal.payeeId, payeeAddressId: proposal.payeeAddressId, proofId: proof?.id ?? null, actor: { credentialId: caller.session.credentialId }, at: putForwardAt });
          mark.written = true;
        },
      });
      let answered;
      try {
        answered = await app.inject({
          method: 'POST',
          url: '/v1/payees',
          headers: { ...carried, [EXTERNAL_WALLET_PRESS_HEADER]: opened.ticket },
          payload: {
            displayName,
            addresses: [{ chain: row.network, address: row.address }],
          },
        });
      } finally {
        // No ticket outlives its press, whatever the road answered.
        opened.close();
      }
      let body: { payee?: { id?: unknown }; error?: unknown } | null;
      try {
        body = answered.json() as { payee?: { id?: unknown }; error?: unknown };
      } catch {
        body = null;
      }
      // ALREADY A PAYEE'S BY THE TIME THE LOCK WAS HELD: nothing was written, and the press says where the address stands.
      if (mark.overtaken !== null) return { added: false, said: externalWalletAlreadyPayeeSaid(mark.overtaken) };
      if (answered.statusCode === 201 && typeof body?.payee?.id === 'string' && !mark.written) {
        // THE PROPOSAL WAS WRITTEN AND ITS MARK WAS NOT: the payees' road did not know this request as the press. That
        // is a fault of this server's own, said as one. The proposal stands as an ordinary one, saying nothing of what
        // the address is; it is never passed off as marked.
        const sentence =
          'The address was proposed as a payee’s address, and AER 360 could not record that it was put forward from this register, ' +
          'so the Payees page says nothing of that beside it. Nothing is approved by the proposal. Look at the Payees page before pressing again.';
        throw RefusalError.of('EXTERNAL_WALLET_NOT_PUT_FORWARD', {
          message: sentence,
          detail: { outcome: 'unmarked', cause: sentence },
          provenance: { source: 'payees' },
        });
      }
      if (answered.statusCode === 201 && typeof body?.payee?.id === 'string') {
        // Written by itself, after the payees' road has written its own, so that it follows the proposal on the trail.
        await recordPutForward(ctx.db, { workspaceId, row, actor: { credentialId: caller.session.credentialId }, payeeId: body.payee.id, payeeName: displayName, control });
        return { added: true, said: externalWalletPutForwardDoneSaid({ payeeName: displayName }) };
      }
      // REFUSED BY THE PAYEES' ROAD: said as that road said it.
      const refused = body?.error as { code?: unknown; message?: unknown } | undefined;
      if (refused && typeof refused.code === 'string' && typeof refused.message === 'string' && (REFUSAL_CODES as readonly string[]).includes(refused.code)) {
        throw new RefusalError(refused as ConstructorParameters<typeof RefusalError>[0]);
      }
      // AN ANSWER THIS ROAD COULD NOT READ: said as that, and that what became of the proposal is not known.
      const sentence = `The payees’ road answered in a form this road could not read (HTTP ${answered.statusCode}), so it is not known whether the address was proposed. Look at the Payees page before pressing again.`;
      throw RefusalError.of('EXTERNAL_WALLET_NOT_PUT_FORWARD', {
        message: sentence,
        detail: { outcome: 'malformed', status: String(answered.statusCode), cause: sentence },
        provenance: { source: 'payees' },
      });
    })();
    return { ...(await read(caller)), putForward: { walletId: row.id, ...outcome } };
  });

  /**
   * The register's own judgment of whether a row's address is now the
   * estate's own, for the roads of the proof.
   *
   * READ THROUGH THE TRANSACTION THE ROAD HANDS IT (`within`), NEVER THROUGH
   * THE POOL (Spec AER360-EXT-4, finding 1). As first built this read
   * through `ctx.db` while the road that called it held the wallet's lock
   * inside a transaction: one connection held, a second waited for, and
   * every other request for the same wallet holding a connection while it
   * waited for the lock. With as many at one moment as the pool holds, which
   * serves every estate, nothing moved.
   */
  const nowOwnOf = (caller: ScopedCaller): NowOwnWithin => async (within, row) =>
    (await nowTheEstatesOwn(within, caller.workspace.id, [row])).has(row.id);

  /**
   * ASK FOR A MESSAGE TO SIGN (Spec AER360-EXT-3, group 1). By the hand that
   * may add and remove, of the whole estate. The answer is the register as
   * it now stands, with the message that waits on the wallet's row.
   */
  app.post('/v1/external-wallets/:id/proof/message', async (request): Promise<ExternalWalletsView> => {
    const caller = await requireScopedCaller(ctx, request, MAY_CHANGE, { mutating: true });
    await assertWholeEstate(caller);
    const { id } = z.object({ id: z.string().max(100) }).parse(request.params);
    await askForProofMessage(ctx, {
      workspaceId: caller.workspace.id,
      id,
      actor: { credentialId: caller.session.credentialId },
      nowOwn: nowOwnOf(caller),
    });
    return read(caller);
  });

  /**
   * BRING THE SIGNATURE (Spec AER360-EXT-3, group 1). THE SIGNATURE ALONE: no
   * road here takes a key, and one that is handed something of the shape of
   * a key or of a recovery phrase refuses it and keeps nothing of it. A
   * signature that proves nothing is refused in the sentence that says what
   * is known of it, and nothing of the wallet changes.
   */
  app.post('/v1/external-wallets/:id/proof', async (request): Promise<ExternalWalletsView> => {
    const caller = await requireScopedCaller(ctx, request, MAY_CHANGE, { mutating: true });
    await assertWholeEstate(caller);
    const { id } = z.object({ id: z.string().max(100) }).parse(request.params);
    const body = proofBody.parse(request.body);
    await bringProof(ctx, {
      workspaceId: caller.workspace.id,
      id,
      signature: body.signature,
      actor: { credentialId: caller.session.credentialId },
      nowOwn: nowOwnOf(caller),
    });
    return read(caller);
  });
}
