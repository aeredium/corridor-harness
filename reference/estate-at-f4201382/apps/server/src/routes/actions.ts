/**
 * THE ACTIONS PAGE (Spec AER360-TRAIL-1).
 *
 *   GET /v1/actions   every administrative act of the estate, read from the
 *                     trail, newest first, in pages by a cursor, narrowed by
 *                     group, by person and by two dates
 *
 * The owner, 10 December 2026: "Vault action in this one, you need to have all
 * the specific requests kept as a historical trail."
 *
 * ─── WHO MAY OPEN IT ────────────────────────────────────────────────────────
 *
 * Exactly who may read the `audit` register, by that register's own guard
 * (`mayDrawRegister`, `routes/exports.ts`): the same standing at the door, and
 * the same reading of the caller's sight. `routes/exports.ts` says at length
 * why the trail is withheld whole from a caller below the root: no row of it
 * records which node of the tree it belongs to, so there is no honest
 * narrowing to perform. A person below the root is told that in one sentence
 * and is shown nothing; the withheld read is recorded as that guard records
 * every one.
 *
 * ─── THE RECORD IS ONLY READ ────────────────────────────────────────────────
 *
 * One road, and it selects. Nothing here, and nothing anywhere, changes or
 * removes a row of `audit_log`; `appendAudit` is its one writer. The file of
 * the rows shown is the `audit` register's own CSV road, which this route
 * names and does not replace.
 */
import type { FastifyInstance } from 'fastify';
import { ACTIONS_READ_AT_THE_ROOT, RefusalError, type ActionsView } from '@aeraccounts/shared';
import type { AppContext } from '../context.js';
import { actionsQuery, readActionsPage } from '../services/actionstrail.js';
import { viewerZone } from '../services/reportperiod.js';
import { trailPeopleOf } from '../services/trailpeople.js';
import { mayDrawRegister } from './exports.js';
import { requireScopedCaller } from './guards.js';

/** The surface a withheld read of this page is recorded under. */
export const ACTIONS_SURFACE = 'actions';

export async function registerActionsRoutes(app: FastifyInstance, ctx: AppContext): Promise<void> {
  app.get('/v1/actions', async (request): Promise<ActionsView> => {
    const caller = await requireScopedCaller(ctx, request, 'viewer');
    if (!(await mayDrawRegister(ctx, caller, 'audit', ACTIONS_SURFACE))) {
      throw RefusalError.of('INTERNAL_AFFAIRS_NOT_SHARED', {
        message: ACTIONS_READ_AT_THE_ROOT,
        detail: { cause: ACTIONS_READ_AT_THE_ROOT, level: String(caller.sight.standing.level) },
        provenance: { source: 'visibility_standings' },
      });
    }
    const asked = actionsQuery.parse(request.query);
    const people = await trailPeopleOf(ctx.db, caller.workspace.id);
    const page = await readActionsPage(
      ctx.db,
      people,
      { workspaceId: caller.workspace.id, zone: viewerZone(caller.session.timeZone).zone },
      asked,
    );
    return {
      requests: page.requests,
      nextCursor: page.nextCursor,
      people: people.people.map((p) => ({ id: p.id, name: p.name })),
      file: `/v1/export/audit.csv?shown=${encodeURIComponent(page.fileToken)}`,
    };
  });
}
