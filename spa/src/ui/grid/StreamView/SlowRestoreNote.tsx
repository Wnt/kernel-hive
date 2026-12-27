import { useEffect, useState } from 'react';
import { slowRestoreCopy } from './bannerCopy';

/** Mounted in the banner while a restore is under way; silent through an ordinary one. */
export function SlowRestoreNote() {
  const [ms, setMs] = useState(0);
  useEffect(() => {
    const began = performance.now();
    const timer = window.setInterval(() => setMs(performance.now() - began), 1000);
    return () => window.clearInterval(timer);
  }, []);
  const text = slowRestoreCopy(ms);
  return text ? <span>{text}</span> : null;
}
