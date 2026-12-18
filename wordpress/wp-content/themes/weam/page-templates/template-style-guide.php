<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-style-guide.php
 * DOES: Draft page that renders every site component once, with its variants and states, so design and QA review them in one place.
 * HOLDS: Colour and type specimens, buttons (two CTAs plus outline) on every surface band, pills, stat card, switch, command card, connector
 *       wall item and pills, calculator output, steps, FAQ, form fields, footer note. Marked noindex. The page is created as a DRAFT, so
 *       visitors get a 404 and only signed-in editors see it.
 */
/* Template Name: Style guide */
defined('ABSPATH') || exit;
add_filter('wp_robots', fn(array $r) => $r + ['noindex' => true, 'nofollow' => true]);
get_header();
$bands = ['white' => 'White band', 'paper' => 'Paper band', 'cream' => 'Cream band', 'ink' => 'Ink band', 'deep' => 'Deep band', 'yellow' => 'Yellow band'];
?>
<section class="sec sec--white sg" id="sg-intro"><div class="wrap">
  <div class="sec__eyebrow">Internal</div>
  <h1 style="font-size:clamp(36px,5vw,64px)">Style guide</h1>
  <p class="sec__lead">Every component the site uses, as it ships. This page is a draft and never indexed. If a component is not here, it is not part of the system.</p>

  <h2 data-sg="type">Type</h2>
  <h1 data-sg="h1" style="font-size:clamp(36px,5vw,64px)">Heading one</h1>
  <h2 data-sg="h2">Heading two</h2>
  <h3 data-sg="h3">Heading three</h3>
  <p data-sg="body">Everything is set in one grotesque family, Schibsted Grotesk: body copy at 17 px on 1.55, headings at weight 700 with tight tracking, figures in the same face. <a href="#sg-intro">A link looks like this</a>, and <strong>strong text</strong> is 600.</p>
  <div class="sec__eyebrow" data-sg="eyebrow">Eyebrow label</div>
  <p class="sec__note" data-sg="note">Small print under a section, for example labels such as "examples from demo data".</p>

  <h2 data-sg="colour">Colour</h2>
  <div class="sg__swatches">
    <?php foreach (['yellow' => 'Yellow', 'yellow-hover' => 'Yellow hover', 'yellow-tint' => 'Yellow tint', 'gold-deep' => 'Gold (text on white)', 'white' => 'White', 'card' => 'Card', 'paper' => 'Page',
                   'red' => 'Red (shapes)', 'red-deep' => 'Red (words)', 'red-tint' => 'Red tint', 'blue' => 'Light blue', 'sky' => 'Very light blue',
                   'ink' => 'Brown (ink)', 'ink-deep' => 'Brown deep', 'ink-2' => 'Brown 2', 'ink-3' => 'Brown 3', 'gray' => 'Gray', 'mist' => 'Mist', 'muted' => 'Muted', 'muted-dark' => 'Muted on dark'] as $k => $label) : ?>
      <div class="sg__swatch" style="background:var(--<?php echo esc_attr($k); ?>)"><span><?php echo esc_html($label); ?></span></div>
    <?php endforeach; ?>
  </div>
</div></section>

<?php foreach ($bands as $band => $label) : ?>
<section class="sec sec--<?php echo esc_attr($band); ?>" data-sg-band="<?php echo esc_attr($band); ?>"><div class="wrap">
  <div class="sec__eyebrow"><?php echo esc_html($label); ?></div>
  <h2>Buttons on <?php echo esc_html($band); ?></h2>
  <p class="sec__lead">Two calls to action, one outline, one small size.</p>
  <p style="margin-top:24px;display:flex;gap:14px;flex-wrap:wrap">
    <?php weam_ctas('style-guide-' . $band); ?>
    <a class="btn btn--outline" href="#sg-intro">Outline</a>
    <a class="btn btn--book btn--sm" href="#sg-intro" data-cta="book" data-where="style-guide-<?php echo esc_attr($band); ?>-sm">Small</a>
  </p>
</div></section>
<?php endforeach; ?>


<section class="sec sec--paper" data-sg-section="funnel"><div class="wrap">
  <h2>Brand, plan cards and sections</h2>
  <p data-sg="brand"><a class="brand" href="#sg-intro" aria-label="weam|FinanceOS home"><span class="brand__w">weam</span><span class="brand__bar" aria-hidden="true">|</span><span class="brand__os">FinanceOS</span></a></p>
  <div class="paths" data-sg="paths" style="margin-top:24px">
    <article class="path path--small"><span class="path__tag">100 locations or fewer</span><h3>Plan card</h3><p class="path__lead">One card per plan, never a comparison table.</p>
      <ul class="path__list"><li>First point</li><li>Second point</li></ul><p class="path__facts"><span>Starts with <b>a pilot</b></span><span>Needs <b>3 to 5 locations</b></span></p>
      <div class="path__cta"><a class="go" href="#sg-intro">Plan link</a></div></article>
    <article class="path is-match"><span class="path__tag">Over 100 locations</span><h3>Matched plan card</h3><p class="path__lead">The calculator marks the card that fits.</p>
      <ul class="path__list"><li>First point</li></ul><div class="path__cta"><?php weam_cta('book', 'style-guide-path-large'); ?></div></article>
  </div>
  <ul class="sections-nav__grid" data-sg="sections-nav" style="margin-top:24px">
    <li><a class="sections-nav__card sections-nav__card--home" href="#sg-intro"><strong>Home</strong><span>The Home card always comes first.</span></a></li>
    <li><a class="sections-nav__card" href="#sg-intro"><strong>Another section</strong><span>One line that says what is there.</span></a></li>
  </ul>
  <ul class="checks" data-sg="checks"><li>A tick list for problems and inclusions</li><li>Second item</li></ul>
</div></section>

<section class="sec sec--ink" data-sg-section="figures"><div class="wrap">
  <h2>Figures, links and the plan-page hook</h2>
  <ul class="qlist" data-sg="qlist"><li class="qlist__item">A question in big type</li><li class="qlist__item">A second question</li></ul>
  <div class="stats" data-sg="stats-ink"><div class="stat"><b>$129,600</b><h3>Stat on an ink band</h3><small>Illustrative placeholder.</small></div></div>
  <p class="more" data-sg="go"><a class="go" href="#sg-intro">A go link, with its chevron</a></p>
  <div class="aud"><div class="aud__grid"><div><h3>Plan page hook band</h3><p class="aud__other"><a class="go" href="#sg-intro">Other plan link</a></p></div><div class="slot slot--scene"><span class="slot__ph"></span></div></div></div>
</div></section>

<section class="sec hero" data-sg-section="statement" style="padding-block:64px"><div class="wrap">
  <h2>The hero statement</h2>
  <figure class="stmt" data-sg="stmt" style="max-width:640px;margin-top:24px"><div class="stmt__bar"><span class="stmt__title">Royalty match, three ways</span><span class="stmt__tag">DEMO DATA</span></div>
    <ul class="stmt__sources"><li class="src">Source</li><li class="src">Another</li></ul>
    <div class="stmt__body"><table class="stmt__table"><thead><tr><th scope="col">Unit</th><th scope="col">Reported</th><th scope="col">Recorded</th><th scope="col">Deposited</th><th scope="col">Result</th></tr></thead>
      <tbody><tr><th scope="row">Unit 12</th><td>$92,400</td><td>$92,400</td><td>$92,400</td><td><span class="res res--ok">Matched</span></td></tr>
      <tr class="row--gap"><th scope="row">Unit 41</th><td>$184,200</td><td>$196,850</td><td>$196,850</td><td><span class="res res--gap">Gap</span></td></tr></tbody></table></div>
    <p class="stmt__flag"><b>$12,650 unreported.</b> <span>Royalty owed at 6%: $759.</span></p>
    <figcaption class="stmt__foot">Made-up figures.</figcaption></figure>
  <p style="margin-top:20px" data-sg="connect"><button type="button" class="connect"><span class="connect__dot" aria-hidden="true"></span><span>Connect your tools</span></button></p>
  <ul class="tools" style="position:relative;height:90px;margin-top:20px" data-sg="tool" aria-label="Logo chip specimens"><li class="tool" style="--x:12;--y:50;--r:-4;--i:0"><span>Tool name</span></li><li class="tool" style="--x:40;--y:50;--r:4;--i:1"><span>Another tool</span></li></ul>
</div></section>

<section class="sec sec--paper" data-sg-section="ledger"><div class="wrap split">
  <div><h2>Ledger lists</h2><ul class="ledger ledger--plain" data-sg="ledger-plain"><li>A plain line in a ruled list</li><li>A second line</li></ul></div>
  <div><h2>Answer and checklist</h2><ul class="ledger" data-sg="ledger"><li><b>A heading</b><span>The sentence under it.</span></li></ul><ul class="checks checks--cols" data-sg="checks-cols"><li>One</li><li>Two</li></ul></div>
</div></section>

<section class="sec sec--white" data-sg-section="how"><div class="wrap">
  <h2>Three moves: a step beside its screen</h2>
  <div class="how" data-sg="how"><div class="how__row"><div class="step"><h3>We match</h3><p>Every location is matched three ways.</p></div><figure class="screen"><?php get_template_part('template-parts/step-screen', null, ['kind' => 'match']); ?></figure></div></div>
</div></section>

<section class="sec sec--deep" data-sg-section="route"><div class="wrap">
  <h2>The pilot journey</h2>
  <p class="sec__lead">Four stops on a winding road; one marker travels it and changes shape at each stop. journey.js draws the road and moves the marker once, when the section is first seen. Here it is as it looks without script: every stop lit. The marker has four shapes, one per stop (<code>route__g--1</code>, <code>route__g--2</code>, <code>route__g--3</code>, <code>route__g--4</code>); <code>data-form</code> on it picks which one shows. On the home page the stops start dashed (<code>is-live</code>) and light up (<code>is-lit</code>) as the marker arrives.</p>
  <div class="route" data-sg="route">
    <svg class="route__svg" aria-hidden="true" focusable="false"><path class="route__road" d=""/><path class="route__done" d=""/></svg>
    <ol class="route__stops">
      <?php foreach (['Connect', 'Back-fill', 'Reconcile', 'Report'] as $i => $h) : ?>
        <li class="route__stop is-lit"><span class="route__node" aria-hidden="true"><svg viewBox="0 0 24 24" focusable="false"><?php echo weam_route_glyph($i); ?></svg></span><h3><?php echo esc_html($h); ?></h3><p>One line on what happens at this stop.</p></li>
      <?php endforeach; ?>
    </ol>
    <span class="route__rider" aria-hidden="true" data-form="2"><span class="route__core"><?php foreach ([1, 2, 3, 4] as $n) : ?><svg class="route__g route__g--<?php echo (int) $n; ?>" viewBox="0 0 24 24" focusable="false"><?php echo weam_route_glyph($n - 1); ?></svg><?php endforeach; ?></span></span>
    <button type="button" class="route__replay">Play the journey again</button>
  </div>
</div></section>

<section class="sec sec--white" data-sg-section="slots"><div class="wrap">
  <h2>Image slots</h2>
  <div data-sg="slots" style="max-width:960px;margin:0 auto"><?php weam_slot('how-style-guide.png', 'Example wide image', 'wide', 1600, 1000, 'slot--framed'); ?>
    <div class="slot slot--card"><span class="slot__ph"></span><p class="slot__tag">Add file-name.jpg</p></div><div class="slot slot--square"><span class="slot__ph"></span></div></div>
  <div class="faq" data-sg="faq-tools"><div class="faq__tools chips"><button type="button" aria-pressed="true">All</button><button type="button" aria-pressed="false">Group</button></div>
    <div class="faq__group"><h3>Group heading</h3><details><summary>A question in a group</summary><p>The answer.</p></details></div>
    <div class="faq__more"><p>The line that says <b>300+</b> other capabilities exist.</p></div></div>
  <p style="margin-top:24px"><a class="to-top" href="#sg-intro" aria-label="Back to top" style="position:static"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg></a></p>
</div></section>

<section class="sec sec--paper deck" data-sg-section="deck"><div class="wrap">
  <h2>Service postcards</h2>
  <p class="sec__lead">The services, one big postcard each. The first three (<code>dcard--lead</code>) are yellow; after them each card takes its own palette colour (<code>dcard--blue</code>, <code>dcard--ink</code>, <code>dcard--sun</code>, <code>dcard--red</code>), every one with high-contrast text. On a tall, wide screen deck.js adds the <code>is-on</code> state and the cards stack up: one in front, the rest behind as empty outlines. Everywhere else they sit one under the other, as here.</p>
  <ol class="deck__stack" data-sg="dcard">
    <li class="dcard dcard--lead"><div class="dcard__head"><h3>Lead service</h3></div>
      <div class="dcard__body"><div class="dcard__lead"><p class="dcard__kpi">One line that says what it does for you.</p><p class="dcard__mods">Module one, module two</p><a class="go dcard__link" href="#sg-intro">See it work</a></div>
        <ul class="dcard__lines"><li>A capability on its own ruled line</li><li>A second capability</li></ul></div></li>
    <li class="dcard dcard--blue"><div class="dcard__head"><h3>Light blue service</h3></div>
      <div class="dcard__body"><div class="dcard__lead"><p class="dcard__kpi">An example figure</p><p class="dcard__mods">Module one, module two</p><a class="go dcard__link" href="#sg-intro">See it work</a></div>
        <ul class="dcard__lines"><li>A capability on its own ruled line</li><li>A second capability</li></ul></div></li>
    <li class="dcard dcard--ink"><div class="dcard__head"><h3>Brown service</h3></div>
      <div class="dcard__body"><div class="dcard__lead"><p class="dcard__kpi">An example figure</p><p class="dcard__mods">Module one, module two</p><a class="go dcard__link" href="#sg-intro">See it work</a></div>
        <ul class="dcard__lines"><li>A capability on its own ruled line</li><li>A second capability</li></ul></div></li>
    <li class="dcard dcard--sun"><div class="dcard__head"><h3>Light yellow service</h3></div>
      <div class="dcard__body"><div class="dcard__lead"><p class="dcard__kpi">An example figure</p><p class="dcard__mods">Module one, module two</p><a class="go dcard__link" href="#sg-intro">See it work</a></div>
        <ul class="dcard__lines"><li>A capability on its own ruled line</li><li>A second capability</li></ul></div></li>
    <li class="dcard dcard--red"><div class="dcard__head"><h3>Deep red service</h3></div>
      <div class="dcard__body"><div class="dcard__lead"><p class="dcard__kpi">An example figure</p><p class="dcard__mods">Module one, module two</p><a class="go dcard__link" href="#sg-intro">See it work</a></div>
        <ul class="dcard__lines"><li>A capability on its own ruled line</li><li>A second capability</li></ul></div></li>
    <li class="dcard dcard--more"><div class="dcard__head"><h3>Everything else in the catalogue</h3></div>
      <div class="dcard__body"><div class="dcard__lead"><p class="dcard__kpi">300+</p><p class="dcard__mods">Module one, module two</p><a class="go dcard__link" href="#sg-intro">See it work</a></div>
        <ul class="dcard__lines"><li>A capability on its own ruled line</li><li>A second capability</li></ul></div></li>
  </ol>
  <nav class="deck__nav" aria-label="Example dot buttons" style="display:flex;justify-content:center;gap:10px;margin-top:24px" data-sg="deck-nav"><button type="button" class="deck__dot" aria-label="Current card" aria-current="true"></button><button type="button" class="deck__dot" aria-label="Another card"></button><button type="button" class="deck__dot" aria-label="Another card"></button></nav>
</div></section>

<?php get_template_part('template-parts/footer-trend'); // the footer band: trend-band (words and calls to action) beside trend (the rising chart card) ?>

<section class="sec sec--paper"><div class="wrap">
  <h2>Stat cards</h2>
  <div class="stats" data-sg="stats">
    <div class="stat"><b>12%</b><h3>Example stat</h3><small>Illustrative placeholder, not a claim.</small></div>
    <div class="stat"><b>3.4x</b><h3>Another stat</h3><small>Footnote text sits here.</small></div>
    <div class="stat"><b>0</b><h3>Third stat</h3><small>Cards stack on narrow screens.</small><p style="margin-top:12px"><?php weam_cta('book', 'style-guide-stat'); ?></p></div>
  </div>
</div></section>

<section class="sec sec--white"><div class="wrap">
  <h2>Switch and panels</h2>
  <div class="switch" role="tablist" aria-label="Example switch" data-sg="switch">
    <button role="tab" aria-selected="true" type="button">Selected</button>
    <button role="tab" aria-selected="false" type="button">Not selected</button>
  </div>
  <div class="tier" style="margin-top:28px">
    <div class="panel"><h3>Panel</h3><p>White panel on a white band, held by a hairline ring.</p><ul><li>First point</li><li>Second point</li></ul></div>
    <div class="panel"><h3>Panel with CTA</h3><p>The CTA switches to its light-surface colours by itself.</p><?php weam_ctas('style-guide-panel'); ?></div>
  </div>
</div></section>

<section class="sec sec--cream"><div class="wrap">
  <h2>Command cards</h2>
  <div class="cards6" data-sg="cards">
    <article class="card"><div class="card__mods">Module A / Module B</div><h3>Card title</h3><div class="card__kpi">Headline KPI</div><ul><li>First capability</li><li>Second capability</li></ul></article>
    <article class="card card--more"><b>300+</b><h3>other capabilities</h3><p>The tile that says how many more exist.</p></article>
    <article class="card card--link"><div class="card__mods">Linked card</div><h3>Card as a link</h3><div class="card__kpi">Lifts on hover</div><ul><li>Whole card reacts</li></ul><a class="go card__link" href="#sg-intro">Read more</a></article>
  </div>
</div></section>

<section class="sec sec--paper"><div class="wrap">
  <h2>Connector wall</h2>
  <p class="sec__lead wall__count">No connectors are live yet. 34 are on request.</p>
  <div class="wall__pills" data-sg="wall-pills"><button type="button" aria-pressed="true">All (34)</button><button type="button" aria-pressed="false">Accounting (7)</button><button type="button" aria-pressed="false">Payroll (5)</button></div>
  <ul class="wall__grid" data-sg="wall">
    <li class="wall__item wall__item--on-request"><b>Connector name</b><small>On request</small></li>
    <li class="wall__item wall__item--beta"><b>In beta</b><small>Beta</small></li>
    <li class="wall__item wall__item--live"><a class="wall__link" href="#sg-wall"><b>Live connector</b><small>Real-time</small></a></li>
  </ul>
  <p class="wall__empty">The connector list is not available right now.</p>
  <h3>Connector block, card and folded list</h3>
  <nav class="jump" aria-label="Specimen of jump links"><a href="#sg-cat">Accounting and ERP</a><a href="#sg-cat">Payroll and HR</a></nav>
  <div class="cat" id="sg-cat" data-sg="cat">
    <div class="cat__head"><h3 class="cat__h">Kind of tool</h3><span class="cat__n">7 connectors</span></div>
    <p class="cat__lead">One sentence about what we do with this kind of tool.</p>
    <ul class="cat__cards">
      <li class="icard"><div class="icard__top"><span class="icard__logo"><span class="icard__mono">Ab</span></span><h4 class="icard__name">Connector name</h4><span class="icard__badge icard__badge--on-request">On request</span></div>
        <p class="icard__desc">A short description of the tool.</p>
        <ul class="icard__list"><li>Reads one thing</li><li>Matches another</li><li>Waits for a person to approve</li></ul></li>
      <li class="icard"><div class="icard__top"><span class="icard__logo"><span class="icard__mono">Cd</span></span><a class="icard__link" href="#sg-cat"><h4 class="icard__name">Live connector</h4></a><span class="icard__badge icard__badge--live">Daily</span><span class="icard__badge icard__badge--beta">Beta</span></div>
        <p class="icard__desc">A short description of the tool.</p>
        <ul class="icard__list"><li>Reads one thing</li><li>Matches another</li><li>Waits for a person to approve</li></ul></li>
    </ul>
    <p class="cat__more"><span>5 more connectors of this kind in the full list</span><button type="button" class="btn btn--outline btn--sm">Show them</button></p>
  </div>
  <details class="dir"><summary>The full list of 34 connectors</summary><p>The category buttons and every tile sit here.</p></details>
</div></section>

<section class="sec sec--white int"><div class="wrap">
  <h2>Connector page</h2>
  <nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="#sg-int">Home</a></li><li><a href="#sg-int">Integrations</a></li><li aria-current="page">Example</li></ol></nav>
  <dl class="int__facts" data-sg="int"><dt>How it syncs</dt><dd>Real-time</dd><dt>Verified in production</dt><dd>January 1, 2026</dd></dl>
  <ul class="int__list"><li>Example item it syncs</li></ul>
  <figure class="int__shot"><div style="background:var(--mist);height:80px;border-radius:var(--r-l)"></div></figure>
  <div class="int__body"><p>Free text from the editor.</p></div>
  <p class="int__note">Example is a trademark of its owner. weam|FinanceOS is not affiliated with or endorsed by them.</p>
  <div class="int__ctas"><?php weam_ctas('style-guide-int'); ?></div>
</div></section>

<section class="sec sec--white pp"><div class="wrap">
  <h2>Product page blocks</h2>
  <p class="pp__kpi"><span class="card__kpi">$6,550 variance caught</span> <span class="pp__kpi-note">Example from demo data, not a customer result.</span></p>
  <div class="pp__block" data-sg="pp"><div class="ba">
    <div class="ba__col ba__col--before"><h3>Before</h3><ul><li>A spreadsheet of checklists</li></ul></div>
    <div class="ba__col ba__col--after"><h3>With weam|FinanceOS</h3><ul><li>One list of open items</li></ul></div>
  </div></div>
  <div class="sandbox__rules"><div class="field"><label for="sg-rate">Royalty rate (%)</label><input id="sg-rate" type="number" value="6"></div><button type="button" class="sandbox__reset">Reset the example</button></div>
  <div class="sandbox__scroll" tabindex="0" role="region" aria-label="Example results"><table class="sandbox__table" data-sg="sandbox"><thead><tr><th scope="col">Unit</th><th scope="col">Reported</th><th scope="col">Status</th></tr></thead>
    <tbody><tr><th scope="row">Unit 042</th><td><input type="number" value="118400" aria-label="Reported sales for Unit 042"></td><td><span class="chip chip--warn">Variance</span></td></tr>
    <tr><th scope="row">Unit 017</th><td>$98,000</td><td><span class="chip chip--ok">Matched</span></td></tr>
    <tr><th scope="row">Unit 088</th><td>$76,000</td><td><span class="chip chip--review">Needs review</span><span class="chip__why">System and bank disagree</span></td></tr></tbody></table></div>
  <p class="sandbox__summary is-error" data-sg="summary-error">Enter a reported amount of 0 or more for Unit 042.</p>
  <p class="sandbox__summary" data-sg="summary">3 units: 1 matched, 1 with a variance, 1 needing review. Total royalty shortfall $399.00.</p>
  <details class="sandbox__csv"><summary>Try a spreadsheet of your own (demo only)</summary><p class="sandbox__warn"><strong>Do not upload real data.</strong> Nothing is kept.</p><label class="sandbox__drop">Drop a .csv file here or choose one<input type="file" accept=".csv"></label><label class="sandbox__drop is-over">The same area while a file is dragged over it</label></details>
  <p class="sandbox__note">Demo data and demo rules, not customer results.</p>
  <div class="sandbox__scroll" tabindex="0" role="region" aria-label="Example demo table"><table class="demo" data-sg="demo"><thead><tr><th scope="col">Unit</th><th scope="col">Health score</th></tr></thead><tbody><tr><th scope="row">Unit 112</th><td><meter min="0" max="100" value="94" aria-label="Health score: 94 out of 100"></meter> <span class="demo__num">94</span></td></tr></tbody></table></div>
  <div class="sandbox__scroll" tabindex="0" role="region" aria-label="Example matrix"><table class="matrix" data-sg="matrix"><thead><tr><th scope="col">Capability</th><th scope="col">100 locations or fewer</th><th scope="col">Over 100 locations</th></tr></thead><tbody><tr data-tier="both"><th scope="row">Example capability</th><td>Included</td><td>Included</td></tr></tbody></table></div>
  <div class="switch" role="group" aria-label="Show capabilities for"><button type="button" aria-pressed="true">All</button><button type="button" aria-pressed="false">100 locations or fewer</button><button type="button" aria-pressed="false">Over 100 locations</button></div>
  <div data-sg="ask">
    <p class="ask__label"><strong>Demo data. Not your numbers.</strong> Six fictional franchise units.</p>
    <div class="ask__suggest" role="group" aria-label="Suggested questions"><button type="button" class="ask__chip">Which units reported below their deposits?</button><button type="button" class="ask__chip" disabled>While a question is being answered</button></div>
    <div class="ask__log" tabindex="0" role="region" aria-label="Example conversation">
      <article class="ask__a"><p class="ask__q">You asked: Which unit has the biggest shortfall?</p><p class="ask__text">Unit 120 has the biggest royalty shortfall: $492.00 at 6%.</p><p class="ask__based">Based on</p><ul class="ask__cites"><li><strong>Unit 120</strong><span class="ask__ref">Unit 120, East: reported $143,000, system $151,200, deposits $151,200</span></li></ul></article>
      <article class="ask__a ask__a--refused"><p class="ask__q">You asked: Tell me a joke</p><p class="ask__text">I can only answer questions about the demo royalty data on this page.</p></article>
    </div>
    <p class="ask__status is-error">Please ask in 3 to 500 characters.</p>
    <p class="ask__status is-busy">Working on it...</p>
    <form class="ask__form"><label for="sg-ask">Your question</label><div class="ask__row"><input id="sg-ask" type="text" aria-invalid="true" value="hi"><button type="submit" class="ask__send">Ask</button></div><p class="ask__hint">3 to 500 characters.</p></form>
  </div>
  <div class="pp__body"><p>Free text from the editor sits in this column.</p></div>
  <div class="pp__cta"><p><?php weam_ctas('style-guide-pp'); ?></p></div>
  <div class="pbar" data-sg="pbar"><div class="wrap pbar__in"><?php weam_ctas('style-guide-bar', 'btn--sm'); ?></div></div>
</div></section>

<section class="sec sec--white sec--flush"><div class="wrap">
  <h2>Inner pages</h2>
  <div class="prose" data-sg="prose"><h2>A heading inside long text</h2><p>Body text for security, about, privacy and terms. A <a href="#">link</a> sits in the text.</p><ul><li>A list item</li><li>Another list item</li></ul><p class="prose__updated">Last updated <time datetime="2026-12-12">12 December 2026</time></p><p class="prose__address">Address line one<br>Address line two</p></div>
  <div class="scroll" tabindex="0" role="region" aria-label="Comparison example" data-sg="compare"><table class="compare"><caption class="sr-only">Comparison example</caption><thead><tr><th scope="col"><span class="sr-only">Topic</span></th><th scope="col">Option A</th><th scope="col">Option B</th></tr></thead><tbody><tr><th scope="row">A row</th><td>First value</td><td>Second value</td></tr></tbody></table></div>
  <p class="answer">The answer-first paragraph under a page heading: 40 to 60 words that say what the page is, in a form a search engine or an AI assistant can quote.</p>
  <p class="more"><a class="go" href="#">A link that leads on to another page</a></p>
</div></section>
<section class="sec sec--paper"><div class="wrap">
  <h2>Case studies</h2>
  <div class="cs-list" data-sg="cs"><article class="cs"><div class="cs__who">Customer name</div><h3>Story title</h3><p class="cs__result">Headline result</p><a href="#">Read the story</a></article></div>
  <blockquote class="cs__quote"><p>An approved quote, word for word.</p><footer>Name, role</footer></blockquote>
  <div class="empty"><h3>No stories yet</h3><p>The empty state shown while no customer has given permission.</p></div>
</div></section>
<section class="sec sec--yellow"><div class="wrap sec__center"><h2>A centred closing band</h2><p class="ctas ctas--start"><?php weam_ctas('style-guide-band'); ?></p></div></section>
<section class="sec sec--white"><div class="wrap"><h2>Usage-counts choice</h2>
  <p>Shown fixed to the bottom of the screen until a choice is made. Here it is static so it can be reviewed.</p>
  <div class="consent consent--specimen" data-sg="consent"><div class="consent__in"><div class="consent__text"><h3>Your privacy choices</h3><p>Plain words about what is counted and for how long. <a href="#">Privacy notice</a></p></div><div class="consent__actions"><button type="button" class="consent__btn">Accept counts</button><button type="button" class="consent__btn">Decline</button></div></div></div>
</div></section>
<section class="sec sec--ink"><div class="wrap">
  <p>The footer link that reopens the choice, shown on its dark footer colour:</p>
  <button type="button" class="linkbtn">Privacy choices</button>
</div></section>
<section class="sec sec--white"><div class="wrap"><h2>Phone menu</h2><details class="mnav" data-sg="mnav"><summary>Menu</summary><nav aria-label="Menu example"><a href="#">Services</a><a href="#">Up to 100 locations</a></nav></details></div></section></section>

<section class="sec sec--white"><div class="wrap">
  <h2>Steps</h2>
  <div class="steps" data-sg="steps"><div class="step"><h3>One</h3><p>Counter number comes from CSS.</p></div><div class="step"><h3>Two</h3><p>Second step.</p></div></div>
</div></section>

<section class="sec sec--paper"><div class="wrap">
  <h2>Calculator output</h2>
  <div class="calc" data-sg="calc">
    <div class="calc__in"><div class="calc__field"><div class="calc__top"><label for="sg-range">Slider</label><output for="sg-range">50</output></div><input id="sg-range" type="range" min="0" max="100" value="50" aria-describedby="sg-range-scale"><div class="calc__scale" id="sg-range-scale"><span>0</span><span>100</span></div></div></div>
    <div class="calc__out"><p class="calc__lab">Estimated annual leakage</p><div class="calc__big">$0</div><p class="calc__range">Likely range $0 to $0</p><dl><dt>Line item</dt><dd>$0</dd></dl>
      <details class="calc__how"><summary>How this is calculated</summary><ol class="calc__steps"><li><strong>Step: </strong>3 x 4 = 12</li></ol><p class="calc__note">Estimate, not a promise.</p></details>
      <p class="calc__rec">Suggested next step: Book a call</p>
      <div class="calc__ctas"><?php weam_cta('book', 'style-guide-calc', 'is-recommended'); weam_cta('pilot', 'style-guide-calc'); ?></div></div></div>
</div></section>

<section class="sec sec--white faq"><div class="wrap">
  <h2>FAQ</h2>
  <div data-sg="faq"><details><summary>A closed question</summary><p>The answer is revealed here.</p></details><details open><summary>An open question</summary><p>Open state keeps its lift.</p></details></div>
</div></section>

<section class="sec sec--white"><div class="wrap">
  <h2 class="page-title">Form fields</h2>
  <div class="formgrid page-block">
  <form class="form" data-sg="form" action="#">
    <div class="form__summary" tabindex="-1"><p class="form__summary-title">Please fix the highlighted fields.</p><ul><li><a href="#sg-email">Enter a work email like name@company.com.</a></li></ul></div>
    <p class="form__note">Fields marked <span class="field__req">*</span> are required.</p>
    <div class="field"><label for="sg-a">Text field <span class="field__req" aria-hidden="true">*</span></label><p class="field__hint">A hint sits under the label.</p><input id="sg-a" name="a" placeholder="Placeholder"></div>
    <div class="field"><label for="sg-email">Field with an error</label><input id="sg-email" name="e" aria-invalid="true" aria-describedby="sg-email-err" value="not-an-email"><p class="field__err" id="sg-email-err">Enter a work email like name@company.com.</p></div>
    <div class="field"><label for="sg-b">Select</label><select id="sg-b" name="b"><option>One</option><option>Two</option></select></div>
    <div class="field"><label for="sg-c">Text area</label><textarea id="sg-c" name="c"></textarea></div>
    <div class="field field--check"><label class="check"><input type="checkbox" name="d"><span>A consent checkbox with a clear label.</span></label></div>
    <p class="form__privacy">We use your details to reply to this request. How we handle them is in our <a href="#">privacy notice</a>.</p>
    <button class="btn btn--book" type="submit">Submit</button>
    <div class="form__msg err" role="status">Error message example</div>
  </form>
  <aside class="next"><h3 class="next__title">What happens next</h3><ol class="next__steps"><li>First step.</li><li>Second step.</li><li>Third step.</li></ol></aside>
  </div>
  <div class="form__done page-block" data-sg="done"><h3 class="form__done-title">Thanks, we have your request</h3><p>The confirmation panel replaces the form after sending.</p></div>
  <div class="booking page-block" data-sg="booking"></div>
</div></section>
<?php get_footer();
