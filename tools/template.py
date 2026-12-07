# -*- coding: utf-8 -*-
"""Template compartilhado das páginas internas do site SoftPay.

Cada página traz o próprio conteúdo; daqui saem só as partes que devem ser
idênticas em todo o site: <head>, dados estruturados, navegação, breadcrumbs
e rodapé. Assim nenhuma página é "find and replace" de outra, mas todas
seguem o mesmo padrão de SEO e de layout.
"""

import schema_fonte
import pergunte_ia
import baixar_iphone
from schema_fonte import BASE, ID_ORG, ID_SITE, ID_APP, BING_VERIFICACAO

APP = "https://www.softpaybr.com/auth"
CADASTRO = "https://www.softpaybr.com/auth?ref=alexandrehen_cf9e"  # link de afiliado: vale em todo botão de cadastro; "Entrar" fica em APP
WPP = ("https://wa.me/5599984304630?text=Ol%C3%A1!%20Tenho%20uma%20d%C3%BAvida"
       "%20sobre%20o%20SoftPay.")


def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def _json(obj, indent=2):
    import json
    s = json.dumps(obj, ensure_ascii=False, indent=indent)
    return "\n".join("    " + l if l.strip() else l for l in s.split("\n"))


def render(*, slug, title, description, h1, intro, blocks, faq=None, figura=None,
           artigo=False, passos=None,
           related=None, breadcrumbs=None, cta_title=None, cta_text=None,
           mais=None, publicado=None, updated=None):
    """slug: caminho sem barras nas pontas, ex 'segmentos/mercadinho'."""
    url = "%s/%s/" % (BASE, slug)
    crumbs = breadcrumbs or []
    # Imagem social: a da própria página quando existe. Compartilhar a mesma
    # foto genérica em 49 páginas desperdiça o espaço visual do link.
    og_img = BASE + figura[0] if figura else BASE + "/assets/sistema/pdv.webp"
    og_alt = figura[1] if figura else "Painel do SoftPay aberto em um computador"

    # ---------- dados estruturados (fonte única: schema_fonte.py) ----------
    publicado = publicado or "2026-09-06"
    updated = updated or publicado
    visivel = " ".join([h1, intro, "\n".join(blocks), str(faq or "")])
    graph = schema_fonte.nos_do_site(visivel) + [{
        "@type": "WebPage",
        "@id": url + "#webpage",
        "url": url,
        "name": title,
        "description": description,
        "inLanguage": "pt-BR",
        "isPartOf": {"@id": ID_SITE},
        "about": {"@id": ID_APP},
        "datePublished": publicado,
        "dateModified": updated,
        "primaryImageOfPage": og_img,
    }]

    itens = [{"@type": "ListItem", "position": 1, "name": "Início", "item": BASE + "/"}]
    for i, (nome, href) in enumerate(crumbs, start=2):
        it = {"@type": "ListItem", "position": i, "name": nome}
        if href:
            it["item"] = BASE + href
        itens.append(it)
    graph.append({
        "@type": "BreadcrumbList",
        "@id": url + "#breadcrumb",
        "itemListElement": itens,
    })

    # Guias são conteúdo editorial: Article dá ao Google o autor, a data e o
    # veículo. Sem isso eles são só "uma página" a mais.
    if artigo:
        graph.append({
            "@type": "Article",
            "@id": url + "#article",
            "headline": h1[:110],
            "description": description,
            "image": og_img,
            "inLanguage": "pt-BR",
            "datePublished": publicado,
            "dateModified": updated,
            "author": {"@id": ID_ORG},
            "publisher": {"@id": ID_ORG},
            "isPartOf": {"@id": url + "#webpage"},
            "mainEntityOfPage": {"@id": url + "#webpage"},
        })

    # HowTo só entra quando a página realmente ensina um passo a passo, e os
    # passos abaixo são os mesmos que estão visíveis no texto.
    if passos:
        graph.append({
            "@type": "HowTo",
            "@id": url + "#howto",
            "name": h1,
            "description": description,
            "image": og_img,
            "inLanguage": "pt-BR",
            "step": [{
                "@type": "HowToStep",
                "position": i + 1,
                "name": nome,
                "text": texto,
                "url": url + "#" + ancora,
            } for i, (nome, texto, ancora) in enumerate(passos)],
        })

    if faq:
        graph.append({
            "@type": "FAQPage",
            "@id": url + "#faq",
            "inLanguage": "pt-BR",
            "mainEntity": [{
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            } for q, a in faq],
        })

    ld = _json({"@context": "https://schema.org", "@graph": graph})

    # ---------- breadcrumbs visíveis ----------
    bc_html = ['<nav class="breadcrumb" aria-label="Você está aqui">',
               '        <ol>',
               '          <li><a href="/">Início</a></li>']
    for nome, href in crumbs:
        if href:
            bc_html.append('          <li><a href="%s">%s</a></li>' % (href, esc(nome)))
        else:
            bc_html.append('          <li><span aria-current="page">%s</span></li>' % esc(nome))
    bc_html += ['        </ol>', '      </nav>']
    bc_html = "\n        ".join(bc_html)

    # ---------- FAQ visível ----------
    faq_html = ""
    if faq:
        itens_faq = "\n".join(
            '          <details class="faq-item">\n'
            '            <summary class="faq-question">%s</summary>\n'
            '            <div class="faq-answer"><p>%s</p></div>\n'
            '          </details>' % (esc(q), esc(a)) for q, a in faq)
        faq_html = '''
      <section class="page-faq faq--split" id="perguntas">
        <div class="faq-layout">
          <div class="faq-aside">
            <h2>Perguntas frequentes</h2>
          </div>
          <div class="faq-list">
%s
          </div>
        </div>
      </section>
''' % itens_faq

    # ---------- links relacionados ----------
    rel_html = ""
    if related:
        li = "\n".join(
            '          <li><a href="%s"><strong>%s</strong><span>%s</span></a></li>'
            % (href, esc(nome), esc(desc)) for nome, href, desc in related)
        rel_html = '''
      <section class="page-related">
        <h2>Continue por aqui</h2>
        <ul class="related-grid">
%s
        </ul>
      </section>
''' % li

    # ---------- "veja também": links contextuais para páginas ainda fora do índice
    # (plano calculado por tools/interlinks.py; só as páginas já indexadas o recebem)
    mais_html = ""
    if mais:
        li = "\n".join('          <li><a href="%s">%s</a></li>' % (href, esc(nome))
                       for nome, href in mais)
        mais_html = '''
      <section class="page-mais" aria-labelledby="veja-tambem">
        <h2 id="veja-tambem">Veja também</h2>
        <ul class="mais-lista">
%s
        </ul>
      </section>
''' % li

    # imagem de abertura, logo abaixo do cabeçalho da página
    fig_html = ""
    if figura:
        fig_html = ('      <figure class="page-figure">\n'
                    '        <img src="%s" width="1600" height="667" alt="%s"\n'
                    '             fetchpriority="high" decoding="async" />\n'
                    '      </figure>\n' % (figura[0], esc(figura[1])))

    corpo = "\n".join(blocks)

    return '''<!DOCTYPE html>
<html lang="pt-BR">

<head>
    <meta charset="UTF-8" />
    <!-- Consentimento (LGPD). Ligue trocando false por true — aqui e em
         tools/template.py. Sem aviso na tela (ordem do Victor, 07/12/2026): GA4,
         anúncios, Pixel e Clarity medem sempre; só quem aperta "Recusar a medição"
         na Política de Privacidade (ou já recusou antes) fica de fora. -->
    <script>window.SOFTPAY_CONSENTIMENTO=true;try{window.SOFTPAY_RECUSOU=localStorage.getItem('softpay-consentimento')==='recusado'}catch(e){}
    window.dataLayer=window.dataLayer||[];window.gtag=function(){window.dataLayer.push(arguments)};
    (function(v){gtag('consent','default',{ad_storage:v,ad_user_data:v,ad_personalization:v,analytics_storage:v,wait_for_update:500})})(window.SOFTPAY_RECUSOU?'denied':'granted')</script>

    <!-- Google Tag Manager -->
    <script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
    new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
    j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
    'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
    })(window,document,'script','dataLayer','GTM-MCJHLF3Q');</script>
    <!-- End Google Tag Manager -->
    <!-- Google Analytics 4 da VisionX (G-E8BNV540V5): a contagem de visitas que o Gestão Interna lê.
         Obedece ao mesmo consentimento do GTM (Consent Mode v2 acima). -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-E8BNV540V5"></script>
    <script>window.dataLayer=window.dataLayer||[];window.gtag=window.gtag||function(){window.dataLayer.push(arguments)};
    gtag('js',new Date());gtag('config','G-E8BNV540V5');</script>


    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <title>%(title)s</title>
    <meta name="description" content="%(description)s" />
    <meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large" />
    <meta name="theme-color" content="#1DA1F2" />
    <link rel="canonical" href="%(url)s" />
    %(apple_meta)s
    <meta name="msvalidate.01" content="%(bing)s" />
    <link rel="alternate" type="text/plain" href="/llms.txt" title="SoftPay para assistentes de IA" />

    <meta property="og:type" content="article" />
    <meta property="og:site_name" content="SoftPay" />
    <meta property="og:locale" content="pt_BR" />
    <meta property="og:url" content="%(url)s" />
    <meta property="og:title" content="%(title)s" />
    <meta property="og:description" content="%(description)s" />
    <meta property="og:image" content="%(og_img)s" />
    <meta property="og:image:alt" content="%(og_alt)s" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="%(title)s" />
    <meta name="twitter:description" content="%(description)s" />
    <meta name="twitter:image" content="%(og_img)s" />

    <link rel="preload" href="/fontes/softpay-montserrat-v1.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="dns-prefetch" href="https://connect.facebook.net" />
    <link rel="stylesheet" href="/sistema.css" />
    <link rel="icon" href="/assets/icones e favicon.svg" type="image/svg+xml" />

    <script type="application/ld+json">
%(ld)s
    </script>

    <!-- Meta Pixel (mesmos IDs da home) -->
    <script>
    !function(f,b,e,v,n,t,s)
    {if(f.fbq)return;n=f.fbq=function(){n.callMethod?
    n.callMethod.apply(n,arguments):n.queue.push(arguments)};
    if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
    n.queue=[];t=b.createElement(e);t.async=!0;
    t.src=v;s=b.getElementsByTagName(e)[0];
    s.parentNode.insertBefore(t,s)}(window, document,'script',
    'https://connect.facebook.net/en_US/fbevents.js');
    if (window.SOFTPAY_RECUSOU) fbq('consent', 'revoke');
    fbq('init', '1476552610693219');
    fbq('init', '26424939163836170');
    fbq('track', 'PageView');
    </script>
    <noscript><img height="1" width="1" style="display:none"
    src="https://www.facebook.com/tr?id=1476552610693219&ev=PageView&noscript=1"
    /></noscript>
</head>

<body>
    <!-- Google Tag Manager (noscript) -->
    <noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-MCJHLF3Q"
    height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
    <!-- End Google Tag Manager (noscript) -->

    <a class="so-leitor" href="#conteudo">Pular para o conteúdo</a>

    <!-- data-topo: "sim" no alto da página (barra estendida de ponta a ponta,
         clara: data-topo-tom), "nao" depois de rolar (cápsula), igual à home.
         Barra = logo | links no centro | ações. data-p: prioridade do link;
         o "2" sai da barra antes de encostar nas ações (sistema.css, seção 6). -->
    <nav class="nav" aria-label="Principal" data-topo="sim" data-topo-tom="claro">
        <a class="nav__logo" href="/" aria-label="SoftPay, página inicial">
            <img src="/assets/logo-232.png" width="232" height="84" alt="SoftPay" />
        </a>

        <div class="nav__menu">
            <a class="nav__link" href="/solucoes/" data-p="1">Soluções</a>
            <a class="nav__link" href="/segmentos/" data-p="1">Segmentos</a>
            <a class="nav__link" href="/guias/" data-p="2">Guias</a>
            <a class="nav__link" href="/#planos" data-p="1">Planos</a>
        </div>

        <div class="nav__acoes">
            %(iphone)s
            <div class="nav__conta">
                <a class="nav__link nav__entrar" href="%(app)s">Entrar</a>
                <a class="btn btn--acao" href="%(cadastro)s" data-track="complete-registration">Testar grátis</a>
            </div>
            <button class="nav__hamburguer" type="button" data-gaveta-botao aria-expanded="false" aria-controls="gaveta"
                aria-label="Abrir menu">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"
                    stroke-linecap="round" aria-hidden="true">
                    <path d="M3 6h18M3 12h18M3 18h18" />
                </svg>
            </button>
        </div>
    </nav>
    <script>
        /* topo estendido × cápsula: uma escrita por quadro, só quando o estado muda */
        (function () {
            var nav = document.querySelector('.nav'), pedido = 0, atual = '';
            function marcar() {
                pedido = 0;
                var v = window.scrollY < 8 ? 'sim' : 'nao';
                if (v !== atual) { atual = v; nav.setAttribute('data-topo', v); }
            }
            window.addEventListener('scroll', function () { if (!pedido) pedido = requestAnimationFrame(marcar); }, { passive: true });
            marcar();
        })();
    </script>

    <div class="gaveta" id="gaveta" data-aberta="nao">
        <a href="/solucoes/">Soluções</a>
        <a href="/segmentos/">Segmentos</a>
        <a href="/guias/">Guias</a>
        <a href="/blog/">Blog</a>
        <a href="/perguntas/">Perguntas</a>
        <a href="/#planos">Planos</a>
        %(iphone_gaveta)s
        <a href="%(app)s">Entrar</a>
        <a class="btn btn--acao btn--grande" href="%(cadastro)s">Começar grátis</a>
    </div>

    <main id="conteudo" class="page">
      <div class="shell shell--leitura">
        %(bc)s

        <header class="page-header">
          <h1 class="page-title display">%(h1)s</h1>
          <p class="page-intro">%(intro)s</p>
        </header>

%(fig)s
%(corpo)s
%(faq)s
        <aside class="page-cta">
          <h2 class="display display--cartao">%(cta_title)s</h2>
          <p>%(cta_text)s</p>
          <div class="page-cta-actions">
            <a href="%(cadastro)s" class="btn btn--acao btn--grande" data-track="complete-registration">Começar grátis</a>
            <a href="%(wpp)s" target="_blank" rel="noopener" class="btn btn--linha btn--grande" data-track="whatsapp-support">Falar com o suporte</a>
          </div>
          <p class="page-cta-note">7 dias grátis · sem cartão · sem fidelidade</p>
        </aside>
%(rel)s%(mais)s
      </div>
    </main>

    <footer class="rodape">
        <div class="shell">
            <div class="rodape__ia" style="margin-bottom: clamp(28px, 4vw, 44px)">
%(pia)s
            </div>
            <div class="rodape__grade">
                <div class="rodape__marca">
                    <img src="/assets/logo-claro-232.png" width="232" height="84" loading="lazy"
                         style="height: 2rem; width: auto; margin-bottom: var(--sp-3)" alt="SoftPay" />
                    <p class="apoio" style="color: rgba(255,255,255,0.72); max-width: 32ch">
                        Sistema de gestão em nuvem para comércio: PDV, estoque, caixa, fiado,
                        nota fiscal e loja online.
                    </p>
                </div>

                <div>
                    <h3>Soluções</h3>
                    <ul>
                        <li><a href="/solucoes/sistema-pdv/">Sistema PDV</a></li>
                        <li><a href="/solucoes/sistema-de-estoque/">Estoque</a></li>
                        <li><a href="/solucoes/controle-de-fiado/">Controle de fiado</a></li>
                        <li><a href="/solucoes/loja-online/">Loja online</a></li>
                        <li><a href="/solucoes/nfe/">NF-e</a></li>
                    </ul>
                </div>

                <div>
                    <h3>Para quem</h3>
                    <ul>
                        <li><a href="/segmentos/mercadinho/">Sistema para mercadinho</a></li>
                        <li><a href="/segmentos/loja-de-roupas/">Sistema para loja de roupas</a></li>
                        <li><a href="/segmentos/farmacia/">Sistema para farmácia</a></li>
                        <li><a href="/segmentos/distribuidora/">Sistema para distribuidora de bebidas</a></li>
                        <li><a href="/segmentos/loja-de-bebidas/">Sistema para depósito de bebidas</a></li>
                        <li><a href="/segmentos/papelaria/">Sistema para papelaria</a></li>
                        <li><a href="https://sistemaparaacaiteria.softpaypdv.com/">Sistema para açaiteria</a></li>
                        <li><a href="https://sistemaparapizzaria.softpaypdv.com/">Sistema para pizzaria</a></li>
                        <li><a href="https://sistemaparahamburgueria.softpaypdv.com/">Sistema para hamburgueria</a></li>
                    </ul>
                </div>

                <div>
                    <h3>Aprender</h3>
                    <ul>
                        <li><a href="/guias/como-sair-do-caderno/">Sair do caderno</a></li>
                        <li><a href="/guias/como-controlar-estoque/">Controlar estoque</a></li>
                        <li><a href="/guias/como-calcular-margem-de-lucro/">Calcular margem</a></li>
                        <li><a href="/blog/">Blog</a></li>
                        <li><a href="/perguntas/">Perguntas</a></li>
                    </ul>
                </div>

                <div>
                    <h3>SoftPay</h3>
                    <ul>
                        <li><a href="/sobre/">Sobre</a></li>
                        <li><a href="/contato/">Contato</a></li>
                        <li><a href="/termos.html">Termos</a></li>
                        <li><a href="/privacidade.html">Privacidade</a></li>
                        <li><a href="#cookies" data-cookies>Cookies</a></li>
                        <li><a href="/reembolso.html">Reembolso</a></li>
                    </ul>
                </div>
            </div>

            <div class="rodape__base">
                <!-- Padrão das LPs da VisionX (referência viva: o rodapé do FroX):
                     o copyright do produto numa linha só, os contatos como ícones
                     e a assinatura oficial da VisionX — ícone X + ©, sem CNPJ (regra de 05/10/2026). -->
                <p class="rodape__produto">&copy; <span data-ano>2026</span> SoftPay. Todos os direitos reservados.</p>

                <div class="rodape__social">
                    <a href="https://wa.me/5599984304630" target="_blank" rel="noopener" aria-label="WhatsApp do SoftPay: (99) 98430-4630"><svg viewBox="0 0 32 32" aria-hidden="true" focusable="false"><circle cx="16" cy="16" r="16" fill="#25D366"/><path fill="#fff" d="M16.001 6.5c-5.24 0-9.5 4.26-9.5 9.5 0 1.67.44 3.3 1.28 4.74L6.5 25.5l4.9-1.26a9.46 9.46 0 0 0 4.6 1.18c5.24 0 9.5-4.26 9.5-9.5s-4.26-9.42-9.5-9.42zm0 17.3c-1.5 0-2.97-.4-4.25-1.17l-.31-.18-2.91.75.78-2.83-.2-.3a7.63 7.63 0 0 1-1.170-4.07c0-4.23 3.44-7.67 7.67-7.67s7.67 3.44 7.67 7.67-3.45 7.8-7.28 7.8zm4.26-5.74c-.23-.12-1.38-.68-1.6-.76-.21-.08-.37-.12-.52.12-.15.23-.6.76-.73.91-.13.15-.27.17-.5.06-.23-.12-.98-.36-1.87-1.15-.69-.62-1.16-1.39-1.3-1.620-.13-.23-.01-.36.1-.48.11-.11.23-.27.35-.4.12-.14.15-.24.23-.39.08-.15.04-.29-.02-.4-.06-.12-.52-1.26-.72-1.72-.19-.45-.38-.39-.52-.4-.13 0-.29-.01-.45-.01s-.4.06-.62.29c-.21.23-.82.81-.82 1.98s.84 2.29.96 2.45c.12.15 1.66 2.54 4.04 3.56.56.24 1 .39 1.34.5.56.18 1.08.15 1.48.09.45-.07 1.38-.56 1.58-1.11.2-.54.2-1 .14-1.1-.06-.1-.21-.16-.44-.28z"/></svg></a>
                    <a href="mailto:suporte@softpaybr.com" aria-label="E-mail do SoftPay: suporte@softpaybr.com"><svg viewBox="0 0 32 32" aria-hidden="true" focusable="false"><circle cx="16" cy="16" r="16" fill="#1DA1F2"/><path fill="#fff" d="M9 11h14a1.5 1.5 0 0 1 1.5 1.5v7A1.5 1.5 0 0 1 23 21H9a1.5 1.5 0 0 1-1.5-1.5v-7A1.5 1.5 0 0 1 9 11zm.6 1.8 6.4 4.3 6.4-4.3H9.6zm13.1 6.4v-4.7l-6.3 4.2a.8.8 0 0 1-.8 0l-6.3-4.2v4.7h13.4z"/></svg></a>
                </div>

                <a class="rodape__visionx" href="https://visionxma.com/" target="_blank" rel="noopener">
                    <svg class="rodape__x" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
                        <path d="M3 2h5.2l4 6.1L16.4 2H21l-6.4 9.4L21.4 22h-5.2l-4.3-6.6L7.3 22H2.7l6.7-10L3 2z" fill="currentColor"/>
                    </svg>
                    <span>&copy; <span data-ano>2026</span> VisionX &middot; Todos os direitos reservados.</span>
                </a>
            </div>
        </div>
    </footer>

    <a href="%(wpp)s" target="_blank" rel="noopener" class="whatsapp-float" aria-label="Fale conosco no WhatsApp">
        <span class="whatsapp-icon">
            <svg viewBox="0 0 24 24" fill="currentColor" width="28" height="28" aria-hidden="true" focusable="false">
                <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.297-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893A11.821 11.821 0 0020.465 3.488"/>
            </svg>
        </span>
    </a>

    <a href="%(cadastro)s" class="float-cta" data-track="complete-registration">Começar grátis</a>

    <script src="/efeitos.js" defer></script>
    <script src="/rastreio.js" defer></script>
    <script src="/consentimento.js" defer></script>
</body>

</html>
''' % dict(title=esc(title), description=esc(description), url=url, base=BASE,
           ld=ld, bc=bc_html, h1=h1, intro=intro, corpo=corpo, faq=faq_html, fig=fig_html,
           og_img=og_img, og_alt=esc(og_alt),
           pia=pergunte_ia.bloco(slug, h1), iphone=baixar_iphone.BOTAO, iphone_gaveta=baixar_iphone.GAVETA, apple_meta=baixar_iphone.META, rel=rel_html, mais=mais_html, bing=BING_VERIFICACAO, app=APP, cadastro=CADASTRO, wpp=WPP,
           cta_title=esc(cta_title or "Experimente o SoftPay por 7 dias"),
           cta_text=esc(cta_text or ("Teste todos os recursos do plano sem cartão de crédito. "
                                     "Se não fizer sentido para a sua loja, é só não continuar.")))
