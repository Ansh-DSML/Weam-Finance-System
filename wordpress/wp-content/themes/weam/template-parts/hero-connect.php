<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/hero-connect.php
 * DOES: Prints the Hero v2 scene: title, tool tiles, desk and monitor with dashboard, dollar
 *       bills, signal pills and the two CTAs.
 * HOLDS: Markup only. Data comes from inc/hero-data.php; behaviour from assets/js/hero.js; look
 *       from assets/css/hero.css. Tiles show logos from logos/tools or a text fallback.
 */
defined('ABSPATH') || exit;
$tools = weam_hero_tools();
?>
<section class="hero a" data-weam-hero data-total="<?php echo (int) count($tools); ?>" aria-labelledby="hero-title">
  <div class="hero__rain" aria-hidden="true">
    <?php foreach (weam_hero_bills() as $b) : ?>
      <div class="bill fall" style="left:<?php echo esc_attr($b['l']); ?>%;width:<?php echo (int) $b['w']; ?>px;height:<?php echo (int) round($b['w'] * 0.46); ?>px;--r:<?php echo (int) $b['r']; ?>deg;--bd:<?php echo esc_attr($b['bd']); ?>s;--bl:<?php echo esc_attr($b['bl']); ?>s"></div>
    <?php endforeach; ?>
  </div>

  <div class="hero__head">
    <h1 id="hero-title">Every royalty dollar, <em>accounted for</em> as it happens.</h1>
    <p class="hero__sub">Weam sits on top of the tools your franchisees already use and reconciles royalties, ad funds and fees as events happen.</p>
  </div>

  <div class="hero__stage" data-hero-stage aria-hidden="true">     <?php /* the whole scene is illustration; the live region below says what happens */ ?>
    <div class="hero__scene">
      <?php foreach ($tools as $t) :
        $logo = weam_logo_url('tools', $t['slug']); ?>
        <div class="tile" style="left:<?php echo esc_attr($t['x']); ?>px;top:<?php echo esc_attr($t['y']); ?>px;width:<?php echo (int) $t['s']; ?>px;height:<?php echo (int) $t['s']; ?>px;--r:<?php echo (int) $t['r']; ?>deg;--mx:<?php echo (int) $t['mx']; ?>px;--my:<?php echo (int) $t['my']; ?>px;--d:<?php echo esc_attr($t['d']); ?>s;--sd:<?php echo esc_attr($t['sd']); ?>s;--md:<?php echo esc_attr($t['md']); ?>s;--fd:<?php echo esc_attr($t['fd']); ?>s">
          <div class="tile__in">
            <?php if ($logo) : ?><img src="<?php echo esc_url($logo); ?>" alt="<?php echo esc_attr($t['name']); ?>" loading="eager">
            <?php else : ?><span class="tile__label"><?php echo esc_html($t['name']); ?></span><?php endif; ?>
          </div>
        </div>
      <?php endforeach; ?>

      <div class="desk"></div><div class="stand"></div><div class="foot"></div>
      <div class="monitor"><div class="screen">
        <div class="dash">
          <div class="dash__bar"><b>&#9679; WEAM &middot; LIVE</b><i>DEMO DATA</i></div>
          <div class="dash__body">
            <div class="dash__nav"><div class="on">Royalty engine</div><div>Ad fund</div><div>Franchisee P&amp;L</div><div>Collections</div><div>Unbilled work</div><div>Tax readiness</div></div>
            <div class="dash__main">
              <div class="kpis">
                <div class="kpi"><b>$2.41M</b><span>RECONCILED TODAY</span></div>
                <div class="kpi"><b>1,284</b><span>UNITS WATCHED</span></div>
                <div class="kpi kpi--flag"><b>37</b><span>EXCEPTIONS</span></div>
              </div>
              <svg viewBox="0 0 420 92" aria-hidden="true"><polygon points="0,70 70,60 140,50 210,40 280,30 350,20 420,10 420,36 350,40 280,46 210,52 140,58 70,64 0,72" fill="rgba(238,61,80,.55)"/><polyline points="0,70 70,60 140,50 210,40 280,30 350,20 420,10" fill="none" stroke="#F8EDA0" stroke-width="2.5"/><polyline points="0,72 70,64 140,58 210,52 280,46 350,40 420,36" fill="none" stroke="#F2EDDF" stroke-width="2.5" stroke-dasharray="2 5" stroke-linecap="round"/></svg>
              <div class="feed">
                <div><span>ServiceTitan &middot; Job #48213 closed</span><span class="ok">&#9679; matched</span></div>
                <div class="flag"><span>Salesforce &middot; Job closed, no invoice</span><span class="bad">&#9650; flagged</span></div>
              </div>
              <div class="ask"><i>&#10022;</i>Which units reported below their deposits?</div>
            </div>
          </div>
        </div>
      </div></div>

      <div class="deskpad" style="left:530px;top:440px;width:380px;height:16px;border-radius:8px"></div>
      <div class="deskpad" style="left:960px;top:438px;width:40px;height:20px;border-radius:12px"></div>
      <?php foreach (weam_hero_landed() as $l) : ?>
        <div class="land" style="left:<?php echo (int) $l['x']; ?>px;top:<?php echo (int) $l['y']; ?>px;--bl:<?php echo esc_attr($l['bl']); ?>s"><div class="bill" style="transform:perspective(500px) rotateX(66deg) rotateZ(<?php echo (int) $l['rz']; ?>deg)"></div></div>
      <?php endforeach; ?>

      <?php foreach (weam_hero_pills() as $side => $rows) : ?>
        <div class="pills pills--<?php echo $side === 'left' ? 'l' : 'r'; ?>" aria-hidden="true">
          <?php foreach ($rows as $row) : ?><div class="row">
            <?php foreach ($row as $p) : ?><span class="pill pill--<?php echo esc_attr($p[1]); ?>" style="--pd:<?php echo esc_attr($p[2]); ?>s"><?php echo esc_html($p[0]); ?></span><?php endforeach; ?>
          </div><?php endforeach; ?>
        </div>
      <?php endforeach; ?>
    </div>
  </div>

  <div class="hero__cta" data-hero-connect>
    <button type="button" class="btn btn--book" data-hero-go><span data-hero-label>Connect your tools</span>
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>
    <span class="hero__count" aria-hidden="true"><span data-hero-count>0</span> of <?php echo (int) count($tools); ?> connected</span>
    <span class="sr-only" role="status" aria-live="polite" data-hero-announce></span>
  </div>
  <div class="hero__cta" data-hero-ctas hidden><?php weam_ctas('hero'); ?></div>
</section>
