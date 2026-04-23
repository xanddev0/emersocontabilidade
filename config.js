/**
 * URL base da API (sem barra no final).
 * Prioridade: meta[name="api-base"] > window.__API_BASE__ > detecção automática.
 *
 * Em produção (mesmo domínio do site): usa origin + "/api".
 * Em dev com front em outra porta (ex. Live Server): aponta para 127.0.0.1:8000/api.
 */
(function (global) {
  if (!global || typeof global.document === 'undefined') return;

  var meta = global.document.querySelector('meta[name="api-base"]');
  var fromMeta = meta && meta.getAttribute('content');
  if (fromMeta && fromMeta.trim()) {
    global.API_BASE_URL = fromMeta.replace(/\/$/, '');
    return;
  }
  if (global.__API_BASE__) {
    global.API_BASE_URL = String(global.__API_BASE__).replace(/\/$/, '');
    return;
  }

  var loc = global.location;
  var host = loc.hostname;
  var port = loc.port || '';

  if (host === 'localhost' || host === '127.0.0.1') {
    if (port === '8000') {
      global.API_BASE_URL = loc.origin + '/api';
    } else {
      global.API_BASE_URL = 'http://127.0.0.1:8000/api';
    }
  } else {
    global.API_BASE_URL = loc.origin + '/api';
  }
})(typeof window !== 'undefined' ? window : this);
