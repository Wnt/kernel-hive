// The museum on a page of its own, from the same code as /museum, for looking at
// a new hall before it goes to the server: scripts/dev/hall-preview.sh.
import ReactDOM from 'react-dom/client';
import { HashRouter, Route, Routes } from 'react-router-dom';
import { loadGalleryManifest } from '../src/data/galleryManifest';
import { storedLineup } from '../src/data/useManifest';
import MuseumView from '../src/museum/MuseumView';
import { useMuseum } from '../src/state/store';
import '../src/index.css';
import Station from './Station';

void loadGalleryManifest().then((lineup) => {
  // No station answers here, so the screens keep their pictures.
  useMuseum.getState().setVMs(storedLineup(lineup).map((vm) => ({ ...vm, transport: 'showcase' as const })));
  ReactDOM.createRoot(document.getElementById('root')!).render(
    <HashRouter>
      <Routes>
        <Route path="/os/:id" element={<Station />} />
        <Route path="*" element={<MuseumView />} />
      </Routes>
    </HashRouter>,
  );
});
