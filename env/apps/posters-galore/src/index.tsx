import './benchClock'; // [bench] musi być pierwszy
import { createRoot } from 'react-dom/client';

import App from './App';

const container = document.getElementById('root');
if (!container) {
    throw new Error('No container found');
}
const root = createRoot(container);

// [bench] Oryginalnie aplikacja najpierw uruchamiała w przeglądarce fałszywy serwer
// (MSW + fakerest, ./fakeServer). W środowisku badawczym dane obsługuje lokalny serwer
// danych, więc aplikacja renderowana jest od razu.
root.render(<App />);
