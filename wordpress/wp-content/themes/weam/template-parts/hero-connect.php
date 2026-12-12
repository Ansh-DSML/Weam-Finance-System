<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/hero-connect.php
 * DOES: Prints the home hero: eyebrow, title, tool tiles merging into a dashboard card, signal pills, the two CTAs and the four-stage order strip.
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
    <p class="hero__eyebrow">weam.ai | FinanceOS &middot; live financial intelligence for franchise brands</p>
    <h1 id="hero-title">Every royalty dollar, <em>accounted for</em> as it happens.</h1>
    <p class="hero__sub">FinanceOS sits on top of the tools your franchisees already use and reconciles royalties, ad funds and fees as events happen.</p>
  </div>

  <div class="hero__cta" data-hero-connect>
    <button type="button" class="btn btn--book" data-hero-go><span data-hero-label>Connect your tools</span>
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>
    <span class="hero__count" aria-hidden="true"><span data-hero-count>0</span> of <?php echo (int) count($tools); ?> connected</span>
    <span class="sr-only" role="status" aria-live="polite" data-hero-announce></span>
  </div>
  <div class="hero__cta" data-hero-ctas hidden><?php weam_ctas('hero'); ?></div>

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

      <div class="monitor"><div class="screen">
        <div class="dash">
          <div class="dash__bar"><b>&#9679; FINANCEOS &middot; LIVE</b><i>DEMO DATA</i></div>
          <div class="dash__body">
            <div class="dash__nav"><div class="on">Royalty engine</div><div>Ad fund</div><div>Franchisee P&amp;L</div><div>Collections</div><div>Unbilled work</div><div>Tax readiness</div></div>
            <div class="dash__main">
              <div class="kpis">
                <div class="kpi"><b>$2.41M</b><span>RECONCILED TODAY</span></div>
                <div class="kpi"><b>1,284</b><span>UNITS WATCHED</span></div>
                <div class="kpi kpi--flag"><b>37</b><span>EXCEPTIONS</span></div>
              </div>
              <svg viewBox="0 0 420 92" aria-hidden="true"><polygon points="0,70 70,60 140,50 210,40 280,30 350,20 420,10 420,36 350,40 280,46 210,52 140,58 70,64 0,72" fill="rgba(199,182,250,.25)"/><polyline points="0,70 70,60 140,50 210,40 280,30 350,20 420,10" fill="none" stroke="#C7B6FA" stroke-width="2.5"/><polyline points="0,72 70,64 140,58 210,52 280,46 350,40 420,36" fill="none" stroke="#BDB6CC" stroke-width="2.5" stroke-dasharray="2 5" stroke-linecap="round"/></svg>
              <div class="feed">
                <div><span>ServiceTitan &middot; Job #48213 closed</span><span class="ok">&#9679; matched</span></div>
                <div class="flag"><span>Salesforce &middot; Job closed, no invoice</span><span class="bad">&#9650; flagged</span></div>
              </div>
              <div class="ask"><i>&#10022;</i>Which units reported below their deposits?</div>
            </div>
          </div>
        </div>
      </div></div>

      <?php foreach (weam_hero_pills() as $side => $rows) : ?>
        <div class="pills pills--<?php echo $side === 'left' ? 'l' : 'r'; ?>" aria-hidden="true">
          <div class="pills__cap"><?php echo $side === 'left' ? 'Collected' : 'Flagged and routed'; ?></div>
          <?php foreach ($rows as $row) : ?><div class="row">
            <?php foreach ($row as $p) : ?><span class="pill pill--<?php echo esc_attr($p[1]); ?>" style="--pd:<?php echo esc_attr($p[2]); ?>s"><?php echo esc_html($p[0]); ?></span><?php endforeach; ?>
          </div><?php endforeach; ?>
        </div>
      <?php endforeach; ?>
    </div>
  </div>

  <div class="hero__order">
    <p class="hero__order-title">Built in the order money moves.</p>
    <ol aria-label="How FinanceOS closes the gap between reported and real revenue">
      <li><a href="#platform"><b>Capture</b><span>Jobs, invoices and deposits from the tools already in use</span></a></li>
      <li><a href="#platform"><b>Match</b><span>Franchisee reports against jobs and bank deposits</span></a></li>
      <li><a href="#platform"><b>Flag</b><span>Exceptions routed to the person who owns them</span></a></li>
      <li><a href="#pilot"><b>Close</b><span>A tax-ready, audit-ready month, faster</span></a></li>
    </ol>
  </div>
</section>
