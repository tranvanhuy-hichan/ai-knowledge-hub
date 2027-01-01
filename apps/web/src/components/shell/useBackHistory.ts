'use client';

import { useEffect, useState } from 'react';

/** Tells whether there is an earlier page of this application to go back to. */
export function useBackHistory(pathname: string): boolean {
  const [visited, setVisited] = useState<string[]>([pathname]);

  useEffect(() => {
    setVisited((paths) => {
      if (paths[paths.length - 1] === pathname) {
        return paths;
      }
      const isGoingBack = paths[paths.length - 2] === pathname;
      if (isGoingBack) {
        return paths.slice(0, -1);
      }
      return [...paths, pathname];
    });
  }, [pathname]);

  return visited.length > 1;
}
