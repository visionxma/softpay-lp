/* Aviso de medição (LGPD) — mede sempre, com opção de recusar (07/12/2026).
 *
 * Ordem do Victor (07/12/2026): a estatística não pode depender do aceite,
 * porque quase ninguém aceita. Desde então:
 *   - a estatística anônima (GA4 e Microsoft Clarity) roda desde a abertura,
 *     por legítimo interesse (LGPD art. 7º, IX): o <head> sobe com
 *     analytics_storage 'granted' e o Clarity carrega aqui sem esperar clique;
 *   - publicidade (ad_storage, ad_user_data, ad_personalization e o Pixel da
 *     Meta) continua NEGADA até o "Ok" — o GTM do gestor de tráfego
 *     (GTM-MCJHLF3Q) não mudou, só o consent default do site;
 *   - "Recusar" desliga tudo: analytics_storage 'denied', clarity('consent',
 *     false) e Pixel em revoke. A escolha fica guardada no aparelho.
 *
 * O bloco SOFTPAY_CONSENTIMENTO no <head> de cada página (e em
 * tools/template.py) liga este arquivo; com ele em false, nada roda.
 */
(function () {
    'use strict';
    if (!window.SOFTPAY_CONSENTIMENTO) return;

    // ESTILO precisa ser atribuído ANTES do `return` de quem já escolheu: quem
    // já aceitou ou recusou sai cedo, e se a folha de estilo ficasse depois
    // disso, reabrir a escolha pelo link do rodapé injetaria `undefined`.
    // Declaração de função é içada; atribuição de `var`, não.

    var CHAVE = 'softpay-consentimento';
    var POLITICA = '/privacidade';

    // Microsoft Clarity — mapa de calor e gravação de sessão (anônima). Cole
    // aqui o ID do projeto (Configurações → Setup). Vazio: não carrega nada.
    // Sobe na abertura da página; só quem clicou em "Recusar" não é gravado.
    var CLARITY = 'ym1ookdh28';

    function lido() {
        try { return localStorage.getItem(CHAVE); } catch (e) { return null; }
    }
    function grava(v) {
        try { localStorage.setItem(CHAVE, v); } catch (e) { /* navegação privativa */ }
    }

    function gtag() { (window.dataLayer = window.dataLayer || []).push(arguments); }

    // "Ok" libera também a publicidade; "Recusar" desliga estatística e
    // publicidade. Sem escolha, vale o default do <head>: estatística ligada,
    // publicidade negada.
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

    var ESTILO = [
        '.co-barra{position:fixed;left:0;right:0;bottom:0;z-index:60;',
        'background:var(--noite,#06121F);color:#fff;',
        'padding:var(--sp-4,1rem) var(--gutter,1rem);',
        'padding-bottom:calc(var(--sp-4,1rem) + env(safe-area-inset-bottom,0px));',
        'box-shadow:0 -18px 44px -14px rgba(6,18,31,.5);',
        'transform:translateY(100%);transition:transform .38s cubic-bezier(.22,1,.36,1)}',
        '.co-barra[data-visivel="sim"]{transform:none}',
        '.co-caixa{width:100%;max-width:var(--shell,78rem);margin-inline:auto;',
        'display:grid;gap:var(--sp-3,.75rem)}',
        '@media (min-width:56rem){.co-caixa{grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:var(--sp-5,1.5rem)}}',
        '.co-texto{margin:0;font-size:.875rem;line-height:1.5;color:rgba(255,255,255,.8)}',
        '.co-texto a{color:#7FC8F5}',
        '.co-acoes{display:flex;flex-wrap:wrap;gap:var(--sp-2,.5rem)}',
        '.co-acoes>*{flex:1 1 8.5rem}',
        '@media (min-width:56rem){.co-acoes>*{flex:0 0 auto}}',
        '.co-btn{min-height:2.75rem;padding:0 1.15rem;border-radius:9999px;border:1px solid transparent;',
        'font:inherit;font-size:.875rem;font-weight:600;cursor:pointer;',
        'display:inline-flex;align-items:center;justify-content:center;',
        'transition:transform .15s cubic-bezier(.22,1,.36,1)}',
        '.co-btn:active{transform:scale(.98)}',
        '.co-btn--sim{background:#1570C3;color:#fff}',
        '.co-btn--nao{background:transparent;color:#fff;border-color:rgba(255,255,255,.55)}',
        '@media (prefers-reduced-motion:reduce){.co-barra{transition:opacity .2s linear;transform:none;opacity:0}',
        '.co-barra[data-visivel="sim"]{opacity:1}}'
    ].join('');

    // Revogar tem de ser tão fácil quanto aceitar — a ANPD pede que o titular
    // possa retirar o consentimento "de forma facilitada e gratuita". Qualquer
    // link com href="#cookies" ou [data-cookies] reabre a escolha, em qualquer
    // página. É o que o rodapé e a Política de Privacidade usam.
    document.addEventListener('click', function (ev) {
        var a = ev.target.closest && ev.target.closest('[data-cookies], a[href="#cookies"]');
        if (!a) return;
        ev.preventDefault();
        try { localStorage.removeItem(CHAVE); } catch (e) {}
        var velho = document.querySelector('.co-barra');
        if (velho) velho.remove();
        monta();
    });

    var escolha = lido();
    if (escolha === 'aceito' || escolha === 'recusado') {
        aplica(escolha === 'aceito');
        return;
    }
    // Ainda sem escolha: a estatística anônima já roda (default 'granted' no
    // <head>) e o Clarity sobe agora, sem esperar clique.
    sobeClarity();


    function monta() {
        if (!document.getElementById('co-estilo')) {
            var st = document.createElement('style');
            st.id = 'co-estilo';
            st.textContent = ESTILO;
            document.head.appendChild(st);
        }

        var barra = document.createElement('div');
        barra.className = 'co-barra';
        barra.setAttribute('role', 'region');
        barra.setAttribute('aria-label', 'Aviso de medição');
        barra.dataset.visivel = 'nao';
        barra.innerHTML =
            '<div class="co-caixa">' +
              '<p class="co-texto">Usamos medição anônima para melhorar o site. Com “Ok”, também medimos ' +
              'nossos anúncios. <a href="' + POLITICA + '">Política de Privacidade</a>.</p>' +
              '<div class="co-acoes">' +
                '<button type="button" class="co-btn co-btn--nao" data-co="nao">Recusar</button>' +
                '<button type="button" class="co-btn co-btn--sim" data-co="sim">Ok</button>' +
              '</div>' +
            '</div>';
        document.body.appendChild(barra);
        requestAnimationFrame(function () { barra.dataset.visivel = 'sim'; });

        barra.addEventListener('click', function (ev) {
            var b = ev.target.closest('[data-co]');
            if (!b) return;
            var aceitou = b.dataset.co === 'sim';
            grava(aceitou ? 'aceito' : 'recusado');
            aplica(aceitou);
            barra.dataset.visivel = 'nao';
            setTimeout(function () { barra.remove(); }, 400);
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', monta);
    } else {
        monta();
    }
})();
