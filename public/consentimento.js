/* Medição do site — sem aviso na tela (07/12/2026).
 *
 * Ordem do Victor (07/12/2026): tirar o aviso de cookies dos sites, não ajuda
 * em nada. Desde então nada aparece ao visitante:
 *   - GA4, anúncios (ad_storage, ad_user_data, ad_personalization), Pixel da
 *     Meta e Microsoft Clarity medem desde a abertura: o <head> sobe com o
 *     consent 'granted' e o Clarity carrega aqui. O GTM do gestor de tráfego
 *     (GTM-MCJHLF3Q) não mudou, só o consent default do site;
 *   - a recusa continua possível, fora da tela: o botão "Recusar a medição"
 *     da Política de Privacidade (ou qualquer [data-recusar-medicao]) guarda
 *     'recusado' no aparelho e desliga tudo (denied nos 4, clarity('consent',
 *     false), Pixel em revoke). Recusa guardada vale em toda visita seguinte;
 *   - o link "Cookies" do rodapé (#cookies / [data-cookies]) leva à Política
 *     de Privacidade, onde está o botão.
 *
 * O bloco SOFTPAY_CONSENTIMENTO no <head> de cada página (e em
 * tools/template.py) liga este arquivo; com ele em false, nada roda.
 */
(function () {
    'use strict';
    if (!window.SOFTPAY_CONSENTIMENTO) return;

    var CHAVE = 'softpay-consentimento';
    var POLITICA = '/privacidade';

    // Microsoft Clarity — mapa de calor e gravação de sessão (anônima). Cole
    // aqui o ID do projeto (Configurações → Setup). Vazio: não carrega nada.
    // Sobe na abertura da página; só quem recusou a medição não é gravado.
    var CLARITY = 'ym1ookdh28';

    function lido() {
        try { return localStorage.getItem(CHAVE); } catch (e) { return null; }
    }
    function grava(v) {
        try { localStorage.setItem(CHAVE, v); } catch (e) { /* navegação privativa */ }
    }

    function gtag() { (window.dataLayer = window.dataLayer || []).push(arguments); }

    // Recusa desliga estatística e publicidade; sem recusa guardada vale o
    // default do <head>: tudo 'granted'.
    function aplica(aceitou) {
        var v = aceitou ? 'granted' : 'denied';
        gtag('consent', 'update', {
            ad_storage: v, ad_user_data: v, ad_personalization: v, analytics_storage: v
        });
        if (typeof window.fbq === 'function') window.fbq('consent', aceitou ? 'grant' : 'revoke');
        window.dataLayer.push({ event: 'consentimento', consentimento_escolha: aceitou ? 'aceito' : 'recusado' });
        if (aceitou) sobeClarity(); else paraClarity();
    }

    // Carrega uma vez só. Quem recusa e depois dá "Ok" na mesma aba não pode
    // acabar com dois gravadores na página: religa o que já está no ar.
    var clarityNoAr = false;
    function sobeClarity() {
        if (!CLARITY) return;
        if (clarityNoAr) { try { window.clarity('consent'); } catch (e) {} return; }
        clarityNoAr = true;
        (function (c, l, a, r, i, t, y) {
            c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
            t = l.createElement(r); t.async = 1; t.src = 'https://www.clarity.ms/tag/' + i;
            y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
        })(window, document, 'clarity', 'script', CLARITY);
    }
    function paraClarity() {
        if (clarityNoAr && typeof window.clarity === 'function') {
            try { window.clarity('consent', false); } catch (e) {}
        }
    }

    // Botão "Recusar a medição" (Política de Privacidade). Mostra o estado e
    // guarda a escolha no aparelho.
    function pinta(recusado) {
        var els = document.querySelectorAll('[data-medicao-estado]');
        for (var n = 0; n < els.length; n++) {
            els[n].textContent = recusado
                ? 'Medição recusada neste aparelho. Nada mais é medido por aqui.'
                : '';
        }
        var bt = document.querySelectorAll('[data-recusar-medicao]');
        for (var m = 0; m < bt.length; m++) {
            bt[m].disabled = recusado;
            bt[m].textContent = recusado ? 'Medição recusada' : 'Recusar a medição';
        }
    }

    document.addEventListener('click', function (ev) {
        var b = ev.target.closest && ev.target.closest('[data-recusar-medicao]');
        if (b) {
            grava('recusado');
            aplica(false);
            pinta(true);
            return;
        }
        // Link "Cookies" do rodapé: sem aviso na tela, a recusa mora na
        // Política de Privacidade. Fora dela, leva até lá.
        var a = ev.target.closest && ev.target.closest('[data-cookies], a[href="#cookies"]');
        if (!a || document.getElementById('cookies')) return;
        ev.preventDefault();
        location.href = POLITICA + '#cookies';
    });

    function estado() { pinta(lido() === 'recusado'); }
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', estado);
    } else {
        estado();
    }

    var escolha = lido();
    if (escolha === 'recusado') {
        aplica(false);
        return;
    }
    // Sem recusa guardada (inclui quem tinha "aceito" do aviso antigo): tudo
    // já mede pelo default do <head> e o Clarity sobe agora.
    if (escolha === 'aceito') aplica(true); else sobeClarity();
})();
