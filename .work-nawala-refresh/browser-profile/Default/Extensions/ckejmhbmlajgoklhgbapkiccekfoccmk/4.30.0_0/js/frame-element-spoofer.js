// Injecté via le manifest à document_start en world MAIN.
// S'exécute avant tout script de la page, uniquement dans l'iframe du simulateur.
// Idempotent : Chrome ré-exécute le script à chaque navigation de l'iframe, et le Window
// est recyclé en same-origin → on évite l'erreur "Cannot redefine property: frameElement".
//
// Les pages de challenge Cloudflare sont laissées intactes : le challenge échoue en boucle
// dès que l'environnement JS est modifié. Le script tourne avant que le background puisse
// le prévenir : il les reconnaît à l'en-tête Server-Timing « chlray » de leur réponse.
function isCloudflareChallenge() {
    try {
        const navigation = performance.getEntriesByType('navigation')[0];
        return !!navigation && (navigation.serverTiming || []).some(function (timing) { return timing.name === 'chlray'; });
    } catch (e) { return false; }
}

if (window.name === 'mobile-first-simulator' && !isCloudflareChallenge()) {
    try {
        const descriptor = Object.getOwnPropertyDescriptor(window, 'frameElement');
        // Déjà spoofé (getter own, non-configurable) → on ne refait rien.
        const alreadySpoofed = descriptor && descriptor.configurable === false && typeof descriptor.get === 'function';
        if (!alreadySpoofed) {
            Object.defineProperty(window, 'frameElement', {
                get: function () { return null; },
                configurable: false
            });
        }
    } catch (e) { /* property déjà figée par une précédente injection : on l'ignore */ }
}

// Pont de test des modales.
// Le content script (monde isolé) ne peut pas exposer de fonction au monde MAIN de la page.
// On définit donc ici window.displayModale() dans le monde MAIN, mais UNIQUEMENT à la demande
// explicite du simulateur (event 'mf:enable-modale-helper'), pour ne pas polluer le namespace
// global des sites web visités. L'appel relaie la clé au content script via un CustomEvent.
window.addEventListener('mf:enable-modale-helper', function () {
    window.displayModale = function (key) {
        window.dispatchEvent(new CustomEvent('mf:display-modale', { detail: key }));
    };
}, { once: true });