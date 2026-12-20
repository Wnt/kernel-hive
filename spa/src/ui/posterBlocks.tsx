import type { PosterTableBlock } from '../types';
import { renderRuns } from './posterRuns';

/**
 * A poster's pipe table (registry/posters/<id>.md, parsed by
 * scripts/poster_registry.py): a header row and rows of inline runs. Used for
 * a machine's spec sheet -- the processor, memory, storage, the OS inside --
 * where the fixed fact strip above the essay has one row per field for every
 * station and cannot grow per machine. The first column is a row header.
 *
 * A bundle older than this block kind renders nothing for it (Block's switch
 * has no case), so a poster may carry a table before the bundle that draws it.
 */
export function PosterTable({ block, keyPrefix }: { block: PosterTableBlock; keyPrefix: string }) {
  return (
    <div className="exhibit-poster-table-wrap">
      <table className="exhibit-poster-table">
        <thead>
          <tr>
            {block.header.map((cell, index) => (
              <th key={`${keyPrefix}-h${index}`} scope="col">{renderRuns(cell, `${keyPrefix}-h${index}`)}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {block.rows.map((row, rowIndex) => (
            <tr key={`${keyPrefix}-r${rowIndex}`}>
              {row.map((cell, cellIndex) => {
                const key = `${keyPrefix}-r${rowIndex}c${cellIndex}`;
                return cellIndex === 0
                  ? <th key={key} scope="row">{renderRuns(cell, key)}</th>
                  : <td key={key}>{renderRuns(cell, key)}</td>;
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
