/**
 * THE INCOMING TRANSFERS, IN TWO LISTS (Spec AER360-SPAM-1).
 *
 *   GET  /v1/incoming-transfers            one page of one of the estate's two
 *                                          lists, Arrived or Spam, newest
 *                                          first, by a cursor; and always,
 *                                          whichever list is asked, the count
 *                                          of the Spam list
 *   POST /v1/incoming-transfers/:id/mark   one act on one row: mark it spam,
 *                                          or mark it not spam
 *
 * The owner, 10 December 2026: "A person may move an item in or out of Spam,
 * and that act is recorded. The Spam list is always visible with its count,
 * so a real deposit is never hidden silently."
 *
 * ─── WHO MAY READ IT ────────────────────────────────────────────────────────
 *
 * A member who may read the estate, exactly as `GET /v1/deposits` admits one:
 * a session, a provisioned estate, and the viewer's standing. A lending
 * wallet's client is refused as on every read of the estate's own.
 *
 * ─── WHO MAY MARK ───────────────────────────────────────────────────────────
 *
 * A member of the estate who holds the author's or the approver's standing,
 * signed in. One person's act is enough: it moves no digital assets and
 * changes no figure. A viewer and a lending wallet's client are refused by
 * the guard every write of the estate passes, in the refusal those standings
 * already meet on a write, and nobody is refused in words of this file's.
 *
 * ─── WHAT IT READS, AND WHAT IT WRITES ──────────────────────────────────────
 *
 * It reads the rows the watcher of incoming transfers wrote for THIS estate,
 * and nothing of any chain: no door is asked and no token's contract is asked
 * anything. A row of another estate is never read, and a row that is held
 * belongs to no estate yet and is in neither list. It writes a person's mark
 * and the row on the estate's trail that records the act, and nothing else
 * (`services/incomingtransfers.ts`).
 */
import { z } from 'zod';
import type { FastifyInstance } from 'fastify';
import { INCOMING_TRANSFER_MARKS, type IncomingTransferMarkedView, type IncomingTransfersView } from '@aeraccounts/shared';
import type { AppContext } from '../context.js';
import { incomingTransfersQuery, markIncomingTransfer, readIncomingTransfers } from '../services/incomingtransfers.js';
import { requireCaller } from './guards.js';

/** What the act is asked: the one field, `mark`, and one of the two words. */
const markBody = z.object({ mark: z.enum(INCOMING_TRANSFER_MARKS) });

export async function registerIncomingTransferRoutes(app: FastifyInstance, ctx: AppContext): Promise<void> {
  app.get('/v1/incoming-transfers', async (request): Promise<IncomingTransfersView> => {
    const caller = await requireCaller(ctx, request, 'viewer');
    const asked = incomingTransfersQuery.parse(request.query);
    // The store of interviews is read for the one line that says the estate's floor (Spec AER360-FLOOR-1).
    return readIncomingTransfers({ db: ctx.db, onboarding: ctx.onboarding?.db ?? null }, caller.workspace.id, asked);
  });

  app.post('/v1/incoming-transfers/:id/mark', async (request): Promise<IncomingTransferMarkedView> => {
    const caller = await requireCaller(ctx, request, ['author', 'approver'], { mutating: true });
    // A BODY THAT NAMES NO MARK, OR A WORD THAT IS NEITHER, is a malformed
    // request, and the refusal names the field. An absent body is read as one
    // that names nothing, so the field is what is said to be missing.
    const body = markBody.parse(request.body ?? {});
    const { id } = request.params as { id: string };
    return markIncomingTransfer(
      { db: ctx.db },
      { workspaceId: caller.workspace.id, transferId: id, mark: body.mark, credentialId: caller.session.credentialId },
    );
  });
}
