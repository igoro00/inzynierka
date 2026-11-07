import simpleRestProvider from 'ra-data-simple-rest';

// [bench] Oryginalnie: simpleRestProvider('https://demo.api.marmelab.com') obsługiwane przez
// fakerest + MSW w przeglądarce. W środowisku badawczym ten sam protokół obsługuje lokalny
// serwer danych (env/data-server), dostępny pod względną ścieżką /api (proxy).
export default simpleRestProvider(import.meta.env.VITE_API_URL ?? '/api');
