// The museum on a page of its own, from the same code as /museum, for looking at
// a new hall before it goes to the server: scripts/dev/hall-preview.sh.
import ReactDOM from 'react-dom/client';
import { HashRouter, Link, Route, Routes, useParams } from 'react-router-dom';
import { loadGalleryManifest } from '../src/data/galleryManifest';
import MuseumView from '../src/museum/MuseumView';
import { useMuseum } from '../src/state/store';
import '../src/index.css';

function Station() {
  const { id } = useParams();
  return (
    <div className="grid-empty">
      <p>This trial has only the museum. The machine itself runs in Kernel Hive.</p>
      <p><a href={`https://kernelhive.madekivi.fi/os/${id}`} target="_blank" rel="noreferrer">Open it there</a></p>
      <p><Link to={`/?at=${id}`}>Back to the museum</Link></p>
    </div>
  );
}

void loadGalleryManifest().then((lineup) => {
  // No station answers here, so the screens keep their pictures.
  useMuseum.getState().setVMs(lineup.map((vm) => ({ ...vm, transport: 'showcase' as const })));
  ReactDOM.createRoot(document.getElementById('root')!).render(
    <HashRouter>
      <Routes>
        <Route path="/os/:id" element={<Station />} />
        <Route path="*" element={<MuseumView />} />
      </Routes>
    </HashRouter>,
  );
});
