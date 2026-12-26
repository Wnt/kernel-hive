import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useMuseum } from '../../state/store';
import { AdminNav } from '../AdminNav';
import '../AdminPage.css';
import { WalkinAdminError } from '../walkinAdminApi';
import '../WalkinAdminPanel.css';
import { POSITIONS, question, runs, shownMachines } from './machineRows';
import { fetchMachines, moveMachine, type Access, type Machines } from './machinesApi';
import './machines.css';

const POLL_MS = 5000;

/** /admin/machines: who may use each machine. */
export function MachinesPage() {
  const vms = useMuseum((state) => state.vms);
  const names = useMemo(() => new Map(vms.map((vm) => [vm.id, vm.displayName])), [vms]);
  const [doc, setDoc] = useState<Machines | null>(null);
  const [search, setSearch] = useState('');
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState('');
  const [problem, setProblem] = useState('');
  const [forbidden, setForbidden] = useState(false);
  /** An answer to a question asked before the last change is out of date. */
  const change = useRef(0);

  const failed = useCallback((error: unknown) => {
    if (error instanceof WalkinAdminError && (error.status === 401 || error.status === 403)) setForbidden(true);
    else setProblem(error instanceof Error ? error.message : 'unknown error');
  }, []);
  const load = useCallback(() => {
    const mine = change.current;
    fetchMachines().then((next) => { if (mine === change.current) setDoc(next); }, failed);
  }, [failed]);
  useEffect(() => {
    load();
    const timer = window.setInterval(() => { if (!document.hidden) load(); }, POLL_MS);
    return () => window.clearInterval(timer);
  }, [load]);

  const move = async (id: string, name: string, from: Access, to: Access) => {
    const asked = question(name, from, to);
    if (asked && !window.confirm(asked)) return;
    change.current += 1;
    setBusy(true);
    setResult('');
    setProblem('');
    try {
      const next = await moveMachine(id, to);
      setDoc(next);
      setProblem(next.problem);
      setResult(`${name}: ${POSITIONS.find(({ value }) => value === to)?.label ?? to}.`);
    } catch (error) {
      failed(error);
    } finally {
      change.current += 1;
      setBusy(false);
    }
  };

  const rows = doc ? shownMachines(doc.stations, names, search) : [];
  return (
    <div className="admin-page-scroll">
      <AdminNav />
      <div className="admin-page">
        <header className="admin-page-head">
          <h1>Machines</h1>
          <p className="admin-page-sub">Who may use each machine. A change holds at once and stays over a restart.</p>
        </header>
        <div className="wa-panel">
          <section className="wa-card">
            <h2>What the settings mean</h2>
            <p className="wa-note"><strong>Everyone</strong>: whoever the visitor sign-in switch lets in.</p>
            <p className="wa-note">
              <strong>Invited visitors</strong>: accounts made with an invitation, and admins. Somebody who signed up
              without one does not get in.
            </p>
            <p className="wa-note">
              <strong>Nobody</strong>: the machine is stopped, also for admins, for the home network and for the other
              machines that connect to it. Put back, it starts from its saved state, which can take a few minutes.
            </p>
            <p className="wa-note">Its picture and its card stay in the museum in every case.</p>
          </section>
          {forbidden && <p className="wa-status wa-status--err">Admin sign-in required. <a href="/login">Sign in</a>.</p>}
          {problem && <p className="wa-status wa-status--err" role="alert">{problem}</p>}
          <p className="wa-result" role="status">{result}</p>
          {!doc && !forbidden && !problem && <p className="wa-status">Loading the machines…</p>}
          {doc && (
            <section className="wa-card">
              <input
                className="machines-search" type="search" value={search} placeholder="Find a machine" aria-label="Find a machine"
                onChange={(event) => setSearch(event.target.value)}
              />
              {rows.length === 0 && <p className="wa-note">No machine by that name.</p>}
              <ul className="machines-list">
                {rows.map((row) => (
                  <li key={row.id} className={row.access === 'everyone' ? '' : 'is-kept'}>
                    <span className="machines-name"><a href={`/os/${row.id}`}>{row.name}</a><small>{row.id} · {runs(row.machine)}</small></span>
                    <select
                      value={row.access} disabled={busy} aria-label={`Who may use ${row.name}`}
                      onChange={(event) => void move(row.id, row.name, row.access, event.target.value as Access)}
                    >
                      {POSITIONS.map(({ value, label }) => <option key={value} value={value}>{label}</option>)}
                    </select>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>
      </div>
    </div>
  );
}
