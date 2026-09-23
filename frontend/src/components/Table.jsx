export default function Table({ columns, rows, renderRow, emptyLabel = "Nothing here yet." }) {
  if (rows.length === 0) return <p className="empty-state">{emptyLabel}</p>;
  return (
    <table className="data-table">
      <thead>
        <tr>
          {columns.map((col) => (
            <th key={col}>{col}</th>
          ))}
        </tr>
      </thead>
      <tbody>{rows.map((row) => renderRow(row))}</tbody>
    </table>
  );
}
