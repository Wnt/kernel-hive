import { Link, useParams } from 'react-router-dom';

export default function Station() {
  const { id } = useParams();
  return (
    <div className="grid-empty">
      <p>This trial has only the museum. The machine itself runs in Kernel Hive.</p>
      <p><a href={`https://kernelhive.madekivi.fi/os/${id}`} target="_blank" rel="noreferrer">Open it there</a></p>
      <p><Link to={`/?at=${id}`}>Back to the museum</Link></p>
    </div>
  );
}
