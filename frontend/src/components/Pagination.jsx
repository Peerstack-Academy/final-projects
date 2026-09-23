export default function Pagination({ page, hasNext, hasPrevious, onChange }) {
  if (!hasNext && !hasPrevious) return null;
  return (
    <div className="pagination">
      <button className="btn btn-secondary" disabled={!hasPrevious} onClick={() => onChange(page - 1)}>
        Previous
      </button>
      <span>Page {page}</span>
      <button className="btn btn-secondary" disabled={!hasNext} onClick={() => onChange(page + 1)}>
        Next
      </button>
    </div>
  );
}
