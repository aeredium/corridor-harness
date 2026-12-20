/**
 * The supplier registry (architecture §5) as an API.
 *
 * Reads are open to any role that can see the workspace; writes need `author`;
 * a press on a payee's promotion — sending it for approval, approving it — is
 * decided by the roster the platform collects the approvals on, and by the
 * seats (spec 95): see the guard on the two doors below. Whether the person
 * who proposed may also press is the charter's answer (spec 65), enforced in
 * the service and again by AAP, which is the defence-in-depth §6 asks for
 * everywhere else too.
 */
import { and, asc, eq, inArray } from 'drizzle-orm';
import { z } from 'zod';
import type { FastifyInstance, FastifyRequest } from 'fastify';
import type { AuthenticationResponseJSON } from '@simplewebauthn/types';
import {
  PAYEE_IS_LIQUIDITY_PROVIDER_SAID,
  REMOVAL_COUNT_NOT_READ_SAID,
  RefusalError,
  bitcoinPayingDoorRefusal,
  isBitcoinChain,
  isKnownAsset,
  isKnownChain,
  requireChainAddress,
  type PayeeAddressOriginView,
  type PayeeView,
  type RemovalCountView,
} from '@aeraccounts/shared';
import type { AppContext } from '../context.js';
import type { Db } from '../db/client.js';
import { payeeAddresses, payees, webauthnCredentials } from '../db/schema.js';
import { EXTERNAL_WALLET_PRESS_HEADER, redeemExternalWalletPress } from '../services/externalwalletpress.js';
import { putForwardMarksOf } from '../services/externalwallets.js';
import { newestWrittenCharter } from '../services/approverseats.js';
import { appendAudit } from '../services/audit.js';
import {
  assertQuorumNotRequested,
  changeGovernanceFor,
  changeSignatureRefusal,
  changeSignatureVerdict,
  type ChangeCeremony,
} from '../services/changequorum.js';
import { payeeAddressOriginsSaid } from '../services/payeeorigins.js';
import { workspaceCredential } from '../services/provisioning.js';
import { charterHoldsBitcoin } from '../services/bitcoin/held.js';
import {
  admitPayeePresser,
  agreeToRemoval,
  approveAddress,
  askToRemoveAddress,
  assertPayeeNotVenueContract,
  holdTheAddressesBeingProposed,
  newestWrittenPolicyCharter,
  payeeDoorCharter,
  proposeAddress,
  refreshWhitelistMirror,
  rejectAddress,
  removalViewsFor,
  runsWaitingTo,
  waitingRemovalOf,
  withdrawRemoval,
  type PayeeAdmission,
  type PayeeDeps,
  type PayeeDoor,
  type PendingApprovalStanding,
  type RemovalStanding,
} from '../services/payees.js';
import { assertFresh, deriveChallenge } from '../services/stepup.js';
// THE MARK OF A LIQUIDITY PROVIDER (Spec AER360-INV-1): what the register's
// read shows of it, on a payee that carries it.
import { providerMarksByPayee } from '../services/inventory.js';
import { trailPeopleOf } from '../services/trailpeople.js';
import { buildAuthenticationOptions, verifyAuthentication } from '../services/webauthn.js';
import { charterApprovalFacts, requireCaller, requireChangeSigner, requireScopedCaller } from './guards.js';
// GROUPS OF ADDRESSES AND GROUPS OF WALLETS (Spec AER360-GROUP-1): what a read
// of the payees shows of the groups, and the book a reader's wallets pay.
import { addressGroupsByAddress, bookOfReader } from '../services/groups.js';
import type { Caller, ChangeSigner } from './guards.js';
import { requireSolanaReader } from '../services/solana/road.js';
import { assertNetworkOffered, networkDoorFor } from '../services/networks.js';

const createPayee = z.object({
  displayName: z.string().min(1).max(200),
  defaultAsset: z.string().max(20).optional(),
  defaultChain: z.string().max(40).optional(),
  references: z.record(z.string()).optional(),
  labels: z.array(z.string().max(60)).max(20).optional(),
  addresses: z
    .array(z.object({ chain: z.string().min(1), address: z.string().min(1) }))
    .max(50)
    .optional(),
});

const addAddress = z.object({ chain: z.string().min(1), address: z.string().min(1) });

/**
 * THE PAYEE DOOR'S JUDGMENT OF A BITCOIN ROW (Spec AER360-BTC-2, item 3).
 * (BTC-2) Until that spec every Bitcoin row was refused here,
 * `BITCOIN_HELD_NOT_PAID`: bitcoin was paid to nobody. Since it, the door
 * admits an address on the Bitcoin network for an estate whose written
 * charter says the company holds bitcoin (question C9B); refuses an estate
 * that does not, naming the question; and refuses the test network's row,
 * which is offered to nobody. Nothing is saved on a refusal. The address's
 * own form is judged after this, by `requireChainAddress`.
 */
async function assertBitcoinPayeeDoor(ctx: AppContext, workspaceId: string, chains: readonly string[]): Promise<void> {
  const bitcoin = chains.filter((chain) => isBitcoinChain(chain));
  if (bitcoin.length === 0) return;
  let holdsBitcoin: boolean;
  try {
    holdsBitcoin = charterHoldsBitcoin(await newestWrittenPolicyCharter(ctx.onboarding, workspaceId));
  } catch {
    throw RefusalError.of('POLICY_UNREACHABLE', {
      detail: { cause: 'this estate’s charter could not be read, so whether the company holds bitcoin could not be told' },
      provenance: { source: 'charter' },
    });
  }
  for (const chain of bitcoin) {
    const refused = bitcoinPayingDoorRefusal({ chain, holdsBitcoin, door: 'payee' });
    if (refused) throw new RefusalError(refused);
  }
}

/**
 * A PENDING APPROVAL SAYS WHY (spec 89, count 1) — the fields the answer carries
 * beside its status wherever the result is `pending_promotion` with a ceremony
 * open: the ceremony's own numbers, the roster members who have not yet signed
 * by name (null where the platform gave no roster this estate could read), and
 * the one sentence that says both. Spelled exactly as the spec names them; the
 * estate harness reads these keys.
 */
function pendingOnTheWire(pending: PendingApprovalStanding): {
  approvals: PendingApprovalStanding['approvals'];
  may_still_approve: string[] | null;
  sentence: string;
} {
  return {
    approvals: pending.approvals,
    may_still_approve: pending.mayStillApprove,
    sentence: pending.sentence,
  };
}

/** The change ceremony an approved address is removed under, on the closed list of them (Spec AER360-COUNT-1). */
const REMOVE_AN_ADDRESS_CEREMONY: ChangeCeremony = 'payees.address_removal';

/**
 * THE CHARTER'S RULE FOR AN ADDRESS THAT IS NOT ON ITS LIST, read as the
 * look-up a payment is judged by reads it before signing: the newest written
 * charter's own word, or null where it authored none. Handed to the removal
 * for what it SAYS of the approved runs; it judges nothing here.
 */
function destinationRuleReader(ctx: AppContext, workspaceId: string): () => Promise<string | null> {
  return async () => (await newestWrittenCharter(ctx, workspaceId))?.whitelistMode ?? null;
}

export async function registerPayeeRoutes(app: FastifyInstance, ctx: AppContext): Promise<void> {
  /** The AAP-facing dependencies, or a refusal that names what is missing. */
  const payeeDeps = async (caller: Caller): Promise<PayeeDeps> => {
    if (!ctx.aap || !ctx.master) {
      throw RefusalError.of('AAP_UNREACHABLE', {
        detail: { cause: 'no access-platform client is configured' },
      });
    }
    const cred = await workspaceCredential({ db: ctx.db, master: ctx.master }, caller.workspace.id);
    if (!cred) throw RefusalError.of('WORKSPACE_NOT_PROVISIONED');
    return { db: ctx.db, aap: ctx.aap, cred, readDestinationRule: destinationRuleReader(ctx, caller.workspace.id) };
  };

  /**
   * HOW MANY PEOPLE IT TAKES TO REMOVE AN APPROVED ADDRESS, as the register
   * tells the page before any press (Spec AER360-COUNT-1): the charter's
   * count for changing the approved lists, read where the removal's own road
   * reads it. Read only where an address stands approved, since the act is
   * offered on no other. Where it cannot be read the page is told so, and
   * that a removal is refused until it can be.
   */
  const removalCountFor = async (caller: Caller, listed: readonly PayeeView[]): Promise<RemovalCountView> => {
    if (!listed.some((p) => p.addresses.some((a) => a.whitelistStatus === 'whitelisted'))) return { approvalsRequired: null, notRead: null };
    try {
      const governance = await changeGovernanceFor(ctx, caller.workspace, REMOVE_AN_ADDRESS_CEREMONY);
      return { approvalsRequired: governance.approvalsRequired, notRead: null };
    } catch (err) {
      if (!(err instanceof RefusalError)) throw err;
      return { approvalsRequired: null, notRead: REMOVAL_COUNT_NOT_READ_SAID };
    }
  };

  /**
   * ─── WHAT A PERSON SEES OF THE BOOK (Spec AER360-GROUP-1, part 3) ───────────
   *
   * A PERSON SEES THE BOOK THEIR WALLETS PAY. Where a person's sight is
   * narrowed (`services/visibility.ts`), the register shows them only the
   * addresses in the groups of addresses bound to their wallets' group, and
   * says so; a person of the whole estate sees every address, each with the
   * groups it stands in. A NARROWED PERSON'S SIGHT NEVER FALLS OPEN (Spec
   * AER360-GROUP-2, finding 1): a wallet of theirs in no group brings no
   * address, and where none of their wallets stands in a group the register
   * shows them no address, in a sentence that says why and who can change
   * that (`bookOfReader`). Until that spec such a person was shown the
   * estate's whole book.
   */
  app.get('/v1/payees', async (request) => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    // The mirror is refreshed before it is read, so a status shown here is the
    // platform's current answer rather than whatever was true last week (§5).
    try {
      await refreshWhitelistMirror(await payeeDeps(caller), caller.workspace.id);
    } catch (err) {
      // A refresh failure must not hide the registry — but it must be visible.
      request.log.warn(
        { err: err instanceof Error ? err.message : 'refresh failed' },
        'whitelist mirror refresh failed; statuses shown may be stale',
      );
    }
    const book = await bookOfReader(ctx.db, caller.workspace.id, caller.sight);
    const listed = await listPayees(ctx, caller.workspace.id, { only: book.payeeAddressIds, groupsShown: book.addressGroupIds });
    return {
      payees: listed,
      removal: await removalCountFor(caller, listed),
      // Said to a person whose sight is narrowed to the book their wallets pay; null for the whole book.
      book: { narrowed: book.payeeAddressIds !== null, said: book.said },
    };
  });

  app.post('/v1/payees', async (request, reply) => {
    const caller = await requireCaller(ctx, request, 'author', { mutating: true });
    const body = createPayee.parse(request.body);

    if (body.defaultAsset && !isKnownAsset(body.defaultAsset)) {
      throw RefusalError.of('ASSET_UNKNOWN', { detail: { asset: body.defaultAsset } });
    }
    if (body.defaultChain && !isKnownChain(body.defaultChain)) {
      throw RefusalError.of('CHAIN_NOT_SUPPORTED', { detail: { chain: body.defaultChain } });
    }
    /* A BITCOIN ROW IS JUDGED BY THE CHARTER'S OWN QUESTION (Spec
     * AER360-BTC-2), as a default chain or as an address's, before an address
     * is read and before the list is asked: admitted on the Bitcoin network
     * for an estate that holds bitcoin, refused in words otherwise, and
     * nothing is saved. (BTC-2) Until that spec it was refused for every
     * estate, because bitcoin was paid to nobody. */
    await assertBitcoinPayeeDoor(ctx, caller.workspace.id, [
      ...(body.defaultChain ? [body.defaultChain] : []),
      ...(body.addresses ?? []).map((a) => a.chain),
    ]);
    /* THE DOOR (spec 69, count 4). The chain first, because "that is not an
     * address on Ethereum" is a sentence that needs a chain to be true of, and
     * then the SHAPE — before the transaction below opens, so a payee is never
     * half-created around an address that could never be paid. What is stored is
     * the normalised form, which for an EVM chain is lower-case. */
    const addresses = (body.addresses ?? []).map((a) => {
      if (!isKnownChain(a.chain)) {
        throw RefusalError.of('CHAIN_NOT_SUPPORTED', { detail: { chain: a.chain } });
      }
      return { chain: a.chain, address: requireChainAddress(a.chain, a.address, 'address') };
    });
    /* A PAYEE MUST BE A WALLET (spec 92). After the shape and before the
     * transaction, for the same reason the shape is: a payee is never
     * half-created around an address the client's own charter refuses. The
     * charter is read once for the whole request, and only where there is an
     * address to judge. */
    if (addresses.length > 0) {
      const charter = await payeeDoorCharter(ctx.onboarding, caller.workspace.id);
      for (const a of addresses) assertPayeeNotVenueContract(charter, a);
    }
    /* THE DOOR ASKS THE LIST (Spec AER360-CHAIN-SELECT-1b). Last, after every
     * refusal this door made before, and before the transaction opens: the
     * payee's default chain and every address's chain must be a network the
     * estate may use today — the list the Payees screen offers. Asked only
     * where the request names a chain, and binding only an estate that has
     * written its charter (`services/networks.ts`): an estate that has written
     * none is refused here exactly what it was refused before. */
    if (body.defaultChain || addresses.length > 0) {
      const door = await networkDoorFor(ctx, caller.workspace);
      if (body.defaultChain) assertNetworkOffered(door, body.defaultChain, 'payee');
      for (const a of addresses) assertNetworkOffered(door, a.chain, 'payee');
    }

    /* WHETHER THIS REQUEST IS THE PRESS OF THE EXTERNAL WALLETS PAGE (the
     * security reading of pull request 185, finding 1). That press asks this
     * road as the presser, and what it sends is what any person who may
     * propose a payee can send by hand; so the mark it once put in the
     * payee's name, label and references could be typed by anybody. The mark
     * is now a row only the press writes, and this road is told that the
     * request is the press by a ticket the press opened in this process's
     * memory for this one proposal (`externalwalletpress.ts`): redeemed once,
     * and good only for this estate, this person and this one address. Every
     * other request, one that names a ticket nobody holds among them, is the
     * ordinary proposal it always was, and gets no mark. NOTHING THIS ROAD
     * JUDGES IS CHANGED BY IT: every refusal above was made before this line. */
    const press = redeemExternalWalletPress(request.headers[EXTERNAL_WALLET_PRESS_HEADER], {
      workspaceId: caller.workspace.id,
      credentialId: caller.session.credentialId,
      addresses,
    });

    const payeeId = await ctx.db.transaction(async (tx) => {
      // EVERY ADDRESS THIS PROPOSAL NAMES IS HELD FOR THE ESTATE, FIRST, TO THE END OF THIS TRANSACTION (the security
      // reading of pull request 191, finding 2; `holdTheAddressesBeingProposed`). The press of an external wallet and
      // the putting forward of an address from a connection each looked whether the address already stands on the
      // register under a lock of its own, so one of each in one moment for one address both looked before either had
      // written, and this road wrote both. Each now hands this road its look with its ticket (`press.before`, below),
      // and the look is made here, under this lock: the second of two proposals of one address looks after the first
      // has committed. A lock, and no rule of this road's: a proposal made by hand is written as it always was.
      await holdTheAddressesBeingProposed(tx as unknown as Db, caller.workspace.id, addresses);
      // THE PRESS'S OWN JUDGMENT, AT THE HEAD OF THIS TRANSACTION (the security reading of pull request 185, finding
      // 2): it takes its estate's lock here and reads again whether its address is already a payee's, so that lock is
      // held for this one transaction and never across a request. Where it refuses, nothing below is written.
      // (The putting forward of an address from a connection hands its own look the same way, and writes no mark.)
      if (press) await press.before(tx as unknown as Db);
      const [payee] = await tx
        .insert(payees)
        .values({
          workspaceId: caller.workspace.id,
          displayName: body.displayName,
          defaultAsset: body.defaultAsset ?? null,
          defaultChain: body.defaultChain ?? null,
          references_: body.references ?? {},
          labels: body.labels ?? [],
        })
        .returning();
      if (!payee) throw new Error('failed to create payee');

      const proposed: string[] = [];
      for (const a of addresses) {
        // Every address begins as a PROPOSAL (§5). Nothing is payable until the
        // platform whitelist says so.
        const [written] = await tx
          .insert(payeeAddresses)
          .values({
            payeeId: payee.id,
            chain: a.chain,
            address: a.address,
            whitelistStatus: 'proposed',
            proposedByCredentialId: caller.session.credentialId,
          })
          .returning({ id: payeeAddresses.id });
        if (written) proposed.push(written.id);
      }
      // THE PRESS WRITES ITS MARK, in this transaction: the proposal and its mark are one write.
      if (press) {
        const [payeeAddressId] = proposed;
        if (proposed.length !== 1 || !payeeAddressId) throw new Error('the press proposes one address, and it was not written');
        await press.written(tx as unknown as Db, { payeeId: payee.id, payeeAddressId });
      }
      await appendAudit(tx, {
        workspaceId: caller.workspace.id,
        action: 'payee.created',
        credentialId: caller.session.credentialId,
        subjectId: payee.id,
        detail: { displayName: body.displayName, addresses: addresses.length },
      });
      return payee.id;
    });

    reply.status(201);
    return { payee: (await listPayees(ctx, caller.workspace.id)).find((p) => p.id === payeeId) };
  });

  app.post('/v1/payees/:payeeId/addresses', async (request, reply) => {
    const caller = await requireCaller(ctx, request, 'author', { mutating: true });
    const { payeeId } = z.object({ payeeId: z.string().uuid() }).parse(request.params);
    const body = addAddress.parse(request.body);
    if (!isKnownChain(body.chain)) {
      throw RefusalError.of('CHAIN_NOT_SUPPORTED', { detail: { chain: body.chain } });
    }
    // THE SAME JUDGMENT OF A BITCOIN ROW (Spec AER360-BTC-2), on the road that
    // adds an address to a payee that exists already.
    await assertBitcoinPayeeDoor(ctx, caller.workspace.id, [body.chain]);
    // The same door, on the road that adds an address to a payee that exists
    // already (spec 69, count 4) — and the same stipulation (spec 92): a venue's
    // contract refused at the register is refused at this door too, or the
    // charter's No would hold only for a payee's first address.
    const address = requireChainAddress(body.chain, body.address, 'address');
    assertPayeeNotVenueContract(await payeeDoorCharter(ctx.onboarding, caller.workspace.id), {
      chain: body.chain,
      address,
    });
    const [payee] = await ctx.db
      .select()
      .from(payees)
      .where(and(eq(payees.id, payeeId), eq(payees.workspaceId, caller.workspace.id)));
    if (!payee) throw RefusalError.of('ADDRESS_NOT_WHITELISTED', { detail: { cause: 'no such payee' } });
    // THE DOOR ASKS THE LIST (Spec AER360-CHAIN-SELECT-1b), last, after every
    // refusal this door made before: a new address is written only on a
    // network the estate may use today. An address already saved on a network
    // since dropped is untouched — it is this new write that is refused.
    assertNetworkOffered(await networkDoorFor(ctx, caller.workspace), body.chain, 'payee');

    const [row] = await ctx.db
      .insert(payeeAddresses)
      .values({
        payeeId,
        chain: body.chain,
        address,
        whitelistStatus: 'proposed',
        proposedByCredentialId: caller.session.credentialId,
      })
      .onConflictDoNothing()
      .returning();
    await appendAudit(ctx.db, {
      workspaceId: caller.workspace.id,
      action: 'payee.address.proposed',
      credentialId: caller.session.credentialId,
      subjectId: row?.id ?? payeeId,
      detail: { chain: body.chain, address },
    });
    reply.status(201);
    return { addressId: row?.id ?? null, whitelistStatus: 'proposed' };
  });

  /**
   * Ask the platform to whitelist a proposed address (§5).
   *
   * THE ANSWER IS THE PLATFORM'S, WHATEVER IT IS (spec 79, count 1). Where the
   * client's own change governance holds additions, there is no entry yet and
   * the honest answer says so: `pending_promotion`, a null membership id, and
   * the ceremony's own numbers — which pending transaction is gathering the
   * approvals, how many it needs and how many it holds. This road used to
   * answer 500 to that, twice on 31 August 2026, and record nothing.
   */
  /* THE ROSTER DECIDES WHO MAY PRESS (spec 95, count 1) — the guard on the two
   * payee doors, promote and approve.
   *
   * BEFORE spec 95 this door read `requireCaller(ctx, request, 'author', …)`
   * and the approve door `requireCaller(ctx, request, 'approver', …)`: the
   * standing the estate's policy grants only to a seated credential, which the
   * charter grants to C11's people alone. The platform collects a payee's
   * approvals on the `whitelist_mutation` roster — the census, at C12's count —
   * so Ben, on the roster the platform counted, was refused at this door with
   * "This action needs an approver" before the platform ever heard him.
   *
   * NOW the guard asks for the FLOOR every signed-in credential the policy
   * knows holds — `viewer` — in the fail-closed order `guards.ts` keeps
   * (session, estate, CSRF, a credential the policy knows at all), and hands
   * the standings it evaluated live to the service, where the roster the
   * platform names decides: an active signer of it is admitted, a seated
   * approver is admitted, an author is admitted at the propose door as always,
   * and everybody else meets `NOT_ON_PAYEE_ROSTER` in the roster's own words.
   * The `approver` standing is still asked, unchanged, everywhere else it was —
   * the reject door two routes down among them. */
  /**
   * THE PRESS, JUDGED AT THE DOOR (spec 95, count 1) — before any address is
   * looked up, so a caller who may not press is refused before the estate says
   * anything about what exists. Where the platform holds NO whitelist roster,
   * the door keeps exactly the standing it asked before spec 95, refusal
   * sentence and all: the guard is run again for that standing, because the
   * guard is where the sentence's seat road is composed (spec 58, count 5).
   */
  const admitAtDoor = async (
    request: FastifyRequest,
    caller: Caller,
    door: PayeeDoor,
  ): Promise<{ deps: PayeeDeps; admitted: PayeeAdmission }> => {
    const deps = await payeeDeps(caller);
    const verdict = await admitPayeePresser(deps, {
      workspaceId: caller.workspace.id,
      credentialId: caller.session.credentialId,
      standings: caller.session.roles,
      door,
    });
    if (!verdict.held) {
      await requireCaller(ctx, request, door === 'promote' ? 'author' : 'approver', { mutating: true });
    }
    return { deps, admitted: verdict.admitted };
  };

  app.post('/v1/payees/addresses/:addressId/promote', async (request) => {
    const caller = await requireCaller(ctx, request, 'viewer', { mutating: true });
    const { deps, admitted } = await admitAtDoor(request, caller, 'promote');
    const { addressId } = z.object({ addressId: z.string().uuid() }).parse(request.params);
    await assertAddressInWorkspace(ctx, caller.workspace.id, addressId);
    const { pending, ...result } = await proposeAddress(deps, {
      workspaceId: caller.workspace.id,
      payeeAddressId: addressId,
      admitted,
    });
    // WHY IT WAITS, AND ON WHOM (spec 89, count 1), beside the ceremony's numbers.
    return { ...result, ...(pending ? pendingOnTheWire(pending) : {}) };
  });

  /** The eyes the charter asked for (§5; spec 65, count 1) — and the roster's (spec 95). */
  app.post('/v1/payees/addresses/:addressId/approve', async (request) => {
    const caller = await requireCaller(ctx, request, 'viewer', { mutating: true });
    const { deps, admitted } = await admitAtDoor(request, caller, 'approve');
    const { addressId } = z.object({ addressId: z.string().uuid() }).parse(request.params);
    await assertAddressInWorkspace(ctx, caller.workspace.id, addressId);
    const { status, pending } = await approveAddress(deps, {
      workspaceId: caller.workspace.id,
      payeeAddressId: addressId,
      admitted,
      // WHO MAY BE ONE OF THE EYES IS THE CHARTER'S (spec 65, count 1), read
      // through the one door every approval road reads it through.
      charter: await charterApprovalFacts(ctx, caller),
    });
    /* A PENDING APPROVAL SAYS WHY (spec 89, count 1). On 20 September 2026 this
     * answered `{"whitelistStatus": "pending_promotion"}` to Ada's press while
     * the audit row beside it held `requiredSignatures 2, signaturesCollected 1`.
     * The count, who can still approve, and the sentence now travel with it. */
    return { whitelistStatus: status, ...(pending ? pendingOnTheWire(pending) : {}) };
  });

  app.post('/v1/payees/addresses/:addressId/reject', async (request) => {
    const caller = await requireCaller(ctx, request, 'approver', { mutating: true });
    const { addressId } = z.object({ addressId: z.string().uuid() }).parse(request.params);
    await assertAddressInWorkspace(ctx, caller.workspace.id, addressId);
    const status = await rejectAddress(await payeeDeps(caller), {
      workspaceId: caller.workspace.id,
      payeeAddressId: addressId,
      credentialId: caller.session.credentialId,
    });
    return { whitelistStatus: status };
  });

  /**
   * REMOVE AN ADDRESS THAT STANDS APPROVED (Spec AER360-PAYEE-1). The owner's
   * list of 10 December 2026: "Remove address or addresses."
   *
   * WHO: a member of the estate holding the author's or the approver's
   * standing, signed in. ONE PERSON'S ACT IS ENOUGH, which is the access
   * platform's own law for closing a destination: it can only narrow what the
   * estate pays. (As Spec AER360-PAYEE-1 built it. Since Spec AER360-COUNT-1
   * one person's act is enough only where the charter's count for changing
   * the approved lists is one: see below this comment.) A viewer and a lending wallet's client are refused by the
   * guard every write of the estate passes, in the refusal those standings
   * already meet on a write; no session, and a body or an id that is
   * malformed, meet what they meet on every other write.
   *
   * WHAT: one act on one address. The address is looked up inside this estate
   * first, so one that is another estate's is answered exactly as one that is
   * no address, and nothing says it exists. The service then asks the platform
   * and, on its answer, writes the row and the trail (`removeAddress`).
   *
   * THE ANSWER says how the address stands, who removed it and when as the
   * row holds them, and one sentence of what was done. An address that already
   * stood removed is answered so, as it stands.
   */
  /**
   * ─── AND IT TAKES THE COUNT THE CHARTER SET FOR CHANGING THE APPROVED LISTS ──
   * ─── (Spec AER360-COUNT-1) ───────────────────────────────────────────────────
   *
   * The owner, 18 December 2026: "We are repairing all the lows". Until that
   * spec this road asked no count, though the charter asks the client how
   * many must agree to change the approved lists. WHO MAY ASK is as it stood.
   * HOW MANY MUST AGREE is read from the estate's change governance by the
   * repository's one quorum for a change (`services/changequorum.ts`), under
   * the ceremony `payees.address_removal`, and never from the request: a
   * request that sends a number of its own is refused, as at every change
   * ceremony; and where the governance cannot be read the removal is refused
   * by that file's own refusal, and never falls to one press.
   *
   * Where the count is one, the press removes the address exactly as it did.
   * Where it is more, the press removes nothing: the removal waits on
   * agreement (the two roads below), and the answer says so.
   */
  const removalAnswer = async (workspaceId: string, removal: RemovalStanding) => {
    // BY AGREEMENT, NO ONE NAME STANDS FOR ALL: who asked and each who agreed are named beside the answer, and `by` is nobody's.
    const by =
      removal.removedByCredentialId && !removal.removedByAgreement
        ? (await trailPeopleOf(ctx.db, workspaceId)).nameOf(removal.removedByCredentialId)
        : null;
    return {
      whitelistStatus: removal.status,
      removed: { at: removal.removedAt ? removal.removedAt.toISOString() : null, by },
      // THE RUNS STILL WAITING TO IT (security reading of pull request 178,
      // finding 1): the removal cancels no run, so the answer names each one
      // that is created and not yet paid, and the sentence says them.
      runsWaiting: removal.runsWaiting,
      sentence: removal.sentence,
      // (Spec AER360-COUNT-1) What the removal says of the approved runs, one
      // of three things; the removal that waits on agreement, where one does;
      // and who asked and each who agreed, where it was carried out by several.
      ...(removal.approvedRuns ? { approvedRuns: removal.approvedRuns } : {}),
      ...(removal.removalWaiting ? { removalWaiting: removal.removalWaiting } : {}),
      ...(removal.removedByAgreement ? { removedByAgreement: removal.removedByAgreement } : {}),
    };
  };
  const addressParams = z.object({ addressId: z.string().uuid() });
  const removalLog = (request: FastifyRequest) => ({ error: (fields: Record<string, unknown>, line: string) => request.log.error(fields, line) });

  app.post('/v1/payees/addresses/:addressId/remove', async (request) => {
    const caller = await requireCaller(ctx, request, ['author', 'approver'], { mutating: true });
    // THE CHARTER'S NUMBER, AND THE REQUEST'S REFUSED, before anything is read (Spec AER360-COUNT-1).
    assertQuorumNotRequested(request.body, REMOVE_AN_ADDRESS_CEREMONY);
    const { addressId } = addressParams.parse(request.params);
    await assertAddressInWorkspace(ctx, caller.workspace.id, addressId);
    // Read where every change's count is read; a governance that cannot be read refuses here, in that reader's own refusal.
    const governance = await changeGovernanceFor(ctx, caller.workspace, REMOVE_AN_ADDRESS_CEREMONY);
    const removal = await askToRemoveAddress(await payeeDeps(caller), {
      workspaceId: caller.workspace.id,
      payeeAddressId: addressId,
      credentialId: caller.session.credentialId,
      approvalsRequired: governance.approvalsRequired,
      quorum: { source: governance.source, question: governance.question },
      // WHERE THE REMOVAL SAYS A LOSS OF ITS OWN RECORD (security reading of
      // pull request 178, finding 4): this request's log, where an operator reads.
      log: removalLog(request),
    });
    return removalAnswer(caller.workspace.id, removal);
  });

  /**
   * WHO MAY AGREE TO A REMOVAL THAT WAITS (Spec AER360-COUNT-1), judged the
   * same at both steps and BEFORE a challenge is issued, as the change
   * ceremonies of `routes/connections.ts` judge theirs: that the person may
   * sign a change of the approved lists (`requireChangeSigner`), that a
   * removal of this address of this estate waits, and that the one shared
   * decision (`services/approvallaw.ts`, asked with this change's own facts)
   * lets their signature be one of the eyes. Whether the person who asked
   * counts is that law's verdict, and no rule of this road's.
   */
  const admitToAgree = async (request: FastifyRequest): Promise<{ signer: ChangeSigner; addressId: string; digest: string }> => {
    const signer = await requireChangeSigner(ctx, request, REMOVE_AN_ADDRESS_CEREMONY, { mutating: true });
    const { addressId } = addressParams.parse(request.params);
    await assertAddressInWorkspace(ctx, signer.workspace.id, addressId);
    const removal = await waitingRemovalOf(ctx.db, signer.workspace.id, addressId);
    if (!removal) throw RefusalError.of('ADDRESS_REMOVAL_NOT_WAITING', { detail: { payeeAddressId: addressId }, provenance: { source: 'payee_register' } });
    const { verdict, facts } = await changeSignatureVerdict(
      ctx,
      signer.workspace,
      signer.governance,
      { proposerCredentialId: removal.askedByCredentialId, signerCredentialId: signer.session.credentialId },
      signer.eligibleApproverCredentialIds,
    );
    if (!verdict.may) throw changeSignatureRefusal(verdict.because, facts, REMOVE_AN_ADDRESS_CEREMONY);
    return { signer, addressId, digest: removal.changeDigest };
  };

  const stepupSecret = (): string => ctx.config.STEPUP_HMAC_SECRET ?? 'development-stepup-secret';
  const webauthnConfig = { rpID: ctx.config.RP_ID, origin: ctx.config.ORIGIN, rpName: 'AER 360' };

  /** AGREE, step one: the challenge, bound to this removal's digest, this person and this ceremony. */
  app.post('/v1/payees/addresses/:addressId/remove/agree/options', async (request) => {
    const press = await admitToAgree(request);
    const issuedAtMs = Date.now();
    const challenge = deriveChallenge(stepupSecret(), {
      setDigest: `${press.digest}:${issuedAtMs}`,
      credentialId: press.signer.session.credentialId,
      purpose: REMOVE_AN_ADDRESS_CEREMONY,
    });
    const options = await buildAuthenticationOptions(webauthnConfig, challenge);
    const own = await ctx.db
      .select()
      .from(webauthnCredentials)
      .where(eq(webauthnCredentials.credentialId, press.signer.session.credentialId));
    options.allowCredentials = own
      .filter((r) => r.workspaceId === press.signer.workspace.id)
      .map((r) => ({ id: r.webauthnId, type: 'public-key' as const, transports: r.transports as never }));
    return { options, issuedAtMs, digest: press.digest };
  });

  /**
   * AGREE, step two: the assertion is verified against the digest of the
   * removal that waits now, by the signing credential's own passkey of this
   * estate, and only then is the agreement counted. The agreement that meets
   * the charter's count carries the removal out, by the same function as one
   * press.
   */
  app.post('/v1/payees/addresses/:addressId/remove/agree', async (request) => {
    const press = await admitToAgree(request);
    const body = z.object({ issuedAtMs: z.number().int().positive(), response: z.record(z.unknown()) }).parse(request.body);
    assertFresh(new Date(body.issuedAtMs));
    const expectedChallenge = deriveChallenge(stepupSecret(), {
      setDigest: `${press.digest}:${body.issuedAtMs}`,
      credentialId: press.signer.session.credentialId,
      purpose: REMOVE_AN_ADDRESS_CEREMONY,
    });
    const response = body.response as unknown as AuthenticationResponseJSON;
    if (!response || typeof response.id !== 'string' || response.id.length === 0) {
      throw RefusalError.of('STEP_UP_INVALID', { detail: { cause: 'assertion carried no credential id' } });
    }
    const [stored] = await ctx.db.select().from(webauthnCredentials).where(eq(webauthnCredentials.webauthnId, response.id));
    if (!stored || stored.workspaceId !== press.signer.workspace.id || stored.credentialId !== press.signer.session.credentialId) {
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
    const removal = await agreeToRemoval(await payeeDeps(press.signer), {
      workspaceId: press.signer.workspace.id,
      payeeAddressId: press.addressId,
      credentialId: press.signer.session.credentialId,
      log: removalLog(request),
    });
    return removalAnswer(press.signer.workspace.id, removal);
  });

  /**
   * WITHDRAW A REMOVAL THAT WAITS (Spec AER360-COUNT-1): by the person who
   * asked for it, or by any person who may sign that change. It is recorded
   * who withdrew it and when, and the address stands approved as before. A
   * person who is neither is refused in a sentence that says who may.
   */
  app.post('/v1/payees/addresses/:addressId/remove/withdraw', async (request) => {
    const caller = await requireCaller(ctx, request, 'viewer', { mutating: true });
    const { addressId } = addressParams.parse(request.params);
    await assertAddressInWorkspace(ctx, caller.workspace.id, addressId);
    const removal = await waitingRemovalOf(ctx.db, caller.workspace.id, addressId);
    if (!removal) throw RefusalError.of('ADDRESS_REMOVAL_NOT_WAITING', { detail: { payeeAddressId: addressId }, provenance: { source: 'payee_register' } });
    if (removal.askedByCredentialId !== caller.session.credentialId) {
      try {
        await requireChangeSigner(ctx, request, REMOVE_AN_ADDRESS_CEREMONY, { mutating: true });
      } catch (err) {
        // Not one who may sign the change: said as that. A governance that could not be read travels as its own refusal.
        if (err instanceof RefusalError && (err.refusal.code === 'CHANGE_SIGNER_NOT_ON_ROSTER' || err.refusal.code === 'ROLE_NOT_GRANTED')) {
          throw RefusalError.of('ADDRESS_REMOVAL_WITHDRAWAL_NOT_YOURS', { detail: { payeeAddressId: addressId, removalId: removal.id }, provenance: { source: 'payee_register' } });
        }
        throw err;
      }
    }
    const withdrawn = await withdrawRemoval(await payeeDeps(caller), {
      workspaceId: caller.workspace.id,
      payeeAddressId: addressId,
      credentialId: caller.session.credentialId,
    });
    return removalAnswer(caller.workspace.id, withdrawn);
  });
}

async function assertAddressInWorkspace(
  ctx: AppContext,
  workspaceId: string,
  addressId: string,
): Promise<void> {
  const [row] = await ctx.db
    .select({ id: payeeAddresses.id })
    .from(payeeAddresses)
    .innerJoin(payees, eq(payees.id, payeeAddresses.payeeId))
    .where(and(eq(payeeAddresses.id, addressId), eq(payees.workspaceId, workspaceId)));
  if (!row) {
    throw RefusalError.of('ADDRESS_NOT_WHITELISTED', { detail: { cause: 'no such address' } });
  }
}

/** What the register shows of removals on one address (Spec AER360-COUNT-1): each member only where there is one to show. */
function removalsShown(
  removals: Awaited<ReturnType<typeof removalViewsFor>>,
  addressId: string,
): Pick<PayeeView['addresses'][number], 'removedByAgreement' | 'removalWaiting' | 'approvedRuns'> {
  const removedByAgreement = removals.byAgreement.get(addressId);
  const removalWaiting = removals.waiting.get(addressId);
  const approvedRuns = removals.approvedRuns.get(addressId);
  return {
    ...(removedByAgreement ? { removedByAgreement } : {}),
    ...(removalWaiting ? { removalWaiting } : {}),
    ...(approvedRuns ? { approvedRuns } : {}),
  };
}

/**
 * THE REGISTER, AS ONE READER IS SHOWN IT.
 *
 * `only` (Spec AER360-GROUP-1, part 3) is the book the reader's wallets pay:
 * the payees' addresses in the groups of addresses bound to their wallets'
 * group. Where it is given, no address outside it is read into the answer by
 * any line below, and a payee none of whose addresses is in it is not shown.
 * Null or absent is the estate's whole book, as before that spec.
 *
 * `groupsShown` (security reading of 12d4058, finding 4) is the groups of
 * addresses the reader may be told of on each address. Null or absent is
 * every group. THE TWO CALLERS: the register's read (`GET /v1/payees`), which
 * hands both from the reader's own sight (`bookOfReader`); and the answer to
 * the creation of a payee (`POST /v1/payees`), which hands neither and
 * answers the one payee just created, whose addresses are proposals and stand
 * in no group.
 */
export async function listPayees(
  ctx: AppContext,
  workspaceId: string,
  opts: { only?: ReadonlySet<string> | null; groupsShown?: ReadonlySet<string> | null } = {},
): Promise<PayeeView[]> {
  const only = opts.only ?? null;
  const everyPayee = await ctx.db
    .select()
    .from(payees)
    .where(eq(payees.workspaceId, workspaceId))
    .orderBy(asc(payees.displayName));
  if (everyPayee.length === 0) return [];

  const addresses = (
    await ctx.db
      .select()
      .from(payeeAddresses)
      .where(inArray(payeeAddresses.payeeId, everyPayee.map((r) => r.id)))
      .orderBy(asc(payeeAddresses.chain))
  ).filter((a) => only === null || only.has(a.id));
  const rows = only === null ? everyPayee : everyPayee.filter((p) => addresses.some((a) => a.payeeId === p.id));
  if (rows.length === 0) return [];

  // THE GROUPS OF ADDRESSES EACH ADDRESS STANDS IN (Spec AER360-GROUP-1), as
  // the estate's own rows hold them at this read.
  //
  // ONLY THE GROUPS THE READER MAY BE TOLD OF (security reading of 12d4058,
  // finding 4). Until that finding every standing group that held an address
  // was named on it, read for the whole estate with no regard to sight: a
  // client whose payee was also in another client's book read that book's id
  // and name here, though `GET /v1/groups` would not show it to them.
  // `groupsShown` is the groups of addresses bound to the reader's own
  // wallets' groups; null or absent is every group, for a person of the whole
  // estate.
  const groupsOf = await addressGroupsByAddress(ctx.db, workspaceId, opts.groupsShown ?? null);

  // WHETHER EACH SOLANA ADDRESS CAN BE PAID USDC AT ALL (Spec AER360-SOL-114
  // §3.4): its token account stands, or it "has not received USDC yet" — read
  // live through the estate's two endpoints, once per address. A road that is
  // not open, or one that stops mid-list, is NOT this room's to fix: the rows
  // carry null for what was never read, the screen says nothing beside those
  // addresses, and the stop's own doors already say the stop. The list is
  // never refused over a balance question.
  const solanaUsdc = new Map<string, boolean>();
  const solanaRows = addresses.filter((a) => a.chain === 'solana');
  if (solanaRows.length > 0) {
    let reader: ReturnType<typeof requireSolanaReader> | null = null;
    try {
      reader = requireSolanaReader(ctx.solana);
    } catch {
      reader = null;
    }
    const mint = ctx.solana.settings.usdcMint;
    if (reader && mint !== '') {
      for (const row of solanaRows) {
        try {
          const accounts = await reader.getTokenAccountsByOwner(row.address, mint);
          solanaUsdc.set(row.id, accounts.length > 0);
        } catch {
          // The road stopped on this read: nothing further is asked of it, and
          // every address not yet read carries null beside it.
          break;
        }
      }
    }
  }

  // WHO REMOVED AN ADDRESS, BY THE NAME THE RECORD HOLDS FOR THE SIGN-IN (Spec
  // AER360-PAYEE-1): the one reading the Actions page and the Completed list
  // name a person by. Read only where a removed row holds a credential, so a
  // register with no such row pays nothing for it.
  const namesRemovers = addresses.some((a) => a.whitelistStatus === 'removed' && a.removedByCredentialId !== null);
  const people = namesRemovers ? await trailPeopleOf(ctx.db, workspaceId) : null;

  // THE RUNS STILL WAITING TO AN APPROVED ADDRESS (security reading of pull
  // request 178, finding 1): what the page's question names before the
  // address is removed, because the removal cancels none of them. One read
  // for the register, and only of the rows the act is offered on.
  const runsWaiting = await runsWaitingTo(
    ctx.db,
    workspaceId,
    addresses.filter((a) => a.whitelistStatus === 'whitelisted').map((a) => a.id),
  );

  // WHAT THE REGISTER SHOWS OF REMOVALS (Spec AER360-COUNT-1): on an approved
  // address, the removal that waits on agreement; on a removed one, who asked
  // and each who agreed where several carried it out, and what its removal
  // means for the approved runs, one of three things.
  const removals = await removalViewsFor(
    { db: ctx.db, readDestinationRule: destinationRuleReader(ctx, workspaceId) },
    workspaceId,
    addresses,
    runsWaiting,
  );

  // WHICH ADDRESSES THE PRESS OF THE EXTERNAL WALLETS PAGE PROPOSED (the
  // security reading of pull request 185, finding 1): read from the record
  // only that press writes, and said beside the address in the server's
  // sentence. A payee's name, labels and references are a person's own words
  // and make no mark here.
  const putForward = await putForwardMarksOf(ctx.db, workspaceId, addresses.map((a) => a.id));

  // WHERE AN ADDRESS CAME FROM, BY AER 360'S OWN RECORD (the security reading
  // of pull request 187, finding 1): for an address put forward from one of
  // the estate's connections, the one sentence made from the row written at
  // the putting forward, which no road lets a person write. It is said here,
  // where an address is sent for approval and approved, and never taken from
  // a payee's name or references, which are a person's own text. An address
  // with no such row carries nothing, whatever its payee is named. The
  // register is never refused over it: where the record cannot be read, no
  // origin is said of any address, which is what is said of a typed one.
  let origins = new Map<string, PayeeAddressOriginView>();
  try {
    origins = await payeeAddressOriginsSaid(ctx, workspaceId);
  } catch {
    origins = new Map();
  }

  // THE MARK OF A LIQUIDITY PROVIDER (Spec AER360-INV-1), on each payee that
  // carries it at this moment: since when, and the one sentence of what it
  // means. Read from the estate's own rows; a payee that carries none reads
  // exactly as before.
  const marks = await providerMarksByPayee(ctx.db, workspaceId);

  return rows.map((p) => ({
    ...(marks.has(p.id) ? { liquidityProvider: { since: marks.get(p.id)!.toISOString(), said: PAYEE_IS_LIQUIDITY_PROVIDER_SAID } } : {}),
    id: p.id,
    displayName: p.displayName,
    defaultAsset: p.defaultAsset,
    defaultChain: p.defaultChain,
    references: (p.references_ as Record<string, string>) ?? {},
    labels: (p.labels as string[]) ?? [],
    addresses: addresses
      .filter((a) => a.payeeId === p.id)
      .map((a) => ({
        id: a.id,
        chain: a.chain,
        address: a.address,
        whitelistStatus: a.whitelistStatus as PayeeView['addresses'][number]['whitelistStatus'],
        promotedAt: a.promotedAt ? a.promotedAt.toISOString() : null,
        ...(origins.has(a.id) ? { origin: origins.get(a.id) ?? null } : {}),
        // THE REMOVAL, on a row that stands removed and on no other: who and
        // when as the row holds them, each null where it holds neither (the
        // platform holds the entry deactivated and nobody pressed for it here).
        removed:
          a.whitelistStatus === 'removed'
            ? {
                at: a.removedAt ? a.removedAt.toISOString() : null,
                // (Spec AER360-COUNT-1) Carried out by several, no one name stands for all: who asked and each who agreed are named below.
                by: a.removedByCredentialId && people && !removals.byAgreement.has(a.id) ? people.nameOf(a.removedByCredentialId) : null,
              }
            : null,
        ...removalsShown(removals, a.id),
        runsWaiting: a.whitelistStatus === 'whitelisted' ? (runsWaiting.get(a.id) ?? []) : [],
        platformMembershipId: a.platformMembershipId,
        ...(putForward.has(a.id) ? { putForward: putForward.get(a.id)! } : {}),
        groups: groupsOf.get(a.id) ?? [],
        solanaUsdcAccount: a.chain === 'solana' ? (solanaUsdc.get(a.id) ?? null) : null,
      })),
    createdAt: p.createdAt.toISOString(),
  }));
}
