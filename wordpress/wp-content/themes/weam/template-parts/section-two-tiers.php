<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-two-tiers.php
 * DOES: Home section 3: the 100-or-fewer versus over-100 switcher that lets visitors self-segment.
 * HOLDS: Two tabs and two panels (full finance system vs intelligence layer on top). Behaviour lives in assets/js/tiers.js (arrow keys, ?size=,
 *       calculator hint); there is no inline script, so a strict Content-Security-Policy can be used.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--blush" id="scale"><div class="wrap">
  <div class="sec__eyebrow">Two ways in</div>
  <h2>Keep your systems, or replace the spreadsheets</h2>
  <?php if (!is_page('solutions')) : ?><p class="more"><a href="<?php echo esc_url(home_url('/solutions/')); ?>">Compare the two side by side</a></p><?php endif; ?>
  <div class="switch" role="tablist" aria-label="Brand size">
    <button role="tab" id="tab-small" data-tier="small" aria-selected="true" aria-controls="tier-small" tabindex="0" type="button">100 locations or fewer</button>
    <button role="tab" id="tab-large" data-tier="large" aria-selected="false" aria-controls="tier-large" tabindex="-1" type="button">Over 100 locations</button>
  </div>
<?php
  $ts = weam_tier_modules('100-or-fewer'); $tl = weam_tier_modules('over-100');
  $bar = function (array $t): void { $tot = max(1, $t['total']); ?>
    <div class="minibar" role="img" aria-label="<?php echo esc_attr($t['native'] . ' native, ' . $t['both'] . ' native plus overlay, ' . $t['overlay'] . ' overlay'); ?>">
      <?php foreach ([['native', $t['native']], ['both', $t['both']], ['overlay', $t['overlay']]] as [$k, $n]) : if (!$n) { continue; } ?><span class="seg seg--<?php echo $k; ?>" style="flex:<?php echo (int) $n; ?>"></span><?php endforeach; ?>
    </div>
    <ul class="minibar__key"><?php foreach ([['native', $t['native'], 'Native'], ['both', $t['both'], 'Native + Overlay'], ['overlay', $t['overlay'], 'Overlay']] as [$k, $n, $l]) : if (!$n) { continue; } ?><li><span class="dot dot--<?php echo $k; ?>"></span><?php echo esc_html($l); ?> <b><?php echo (int) $n; ?></b></li><?php endforeach; ?></ul>
  <?php }; ?>
  <div class="tier" id="tier-small" role="tabpanel" aria-labelledby="tab-small">
    <div class="panel panel--lead">
      <h3>Your full finance system</h3>
      <p class="panel__nums"><b><?php echo (int) $ts['total']; ?></b> features <i></i> <b><?php echo (int) $ts['modules_n']; ?></b> modules</p>
      <ul class="ticks ticks--col">
        <li>General ledger with everything QuickBooks offers</li>
        <li>Bills, approvals and payment runs</li>
        <li>Royalty and ad-fund engine built in</li>
        <li>Franchisee P&amp;L, health and risk monitoring</li>
        <li>AI that drafts, with people approving</li>
        <li>Unlimited auditor seats</li>
      </ul>
      <?php $bar($ts); ?>
      <p class="panel__more"><a class="text-link" href="<?php echo esc_url(home_url('/solutions/100-or-fewer/')); ?>">See all <?php echo (int) $ts['total']; ?> features</a></p>
    </div>
    <div class="panel"><h3>Start with</h3><p>A pilot on three to five locations, then move the books over at your pace. Prefer to keep QuickBooks for now? Start with the layer and migrate the ledger later.</p>
      <ul class="ticks ticks--col"><li>Three to five locations connected read-only</li><li>24 to 36 months of history back-filled</li><li>A findings report you can hand to your CFO</li></ul><p class="panel__cta"><?php weam_cta('pilot', 'tier-small'); ?></p></div>
  </div>
  <div class="tier" id="tier-large" role="tabpanel" aria-labelledby="tab-large" hidden>
    <div class="panel panel--lead">
      <h3>An intelligence layer on top</h3>
      <p class="panel__nums"><b><?php echo (int) $tl['total']; ?></b> features <i></i> <b><?php echo (int) $tl['modules_n']; ?></b> modules</p>
      <ul class="ticks ticks--col">
        <li>Your ERP, CRM and field-service tools stay untouched</li>
        <li>Read-only connections, writing back only where approved</li>
        <li>Live three-way match on every unit</li>
        <li>Exceptions routed to owners with an escalation clock</li>
        <li>Connectors, plus file and SFTP fallbacks</li>
        <li>Legacy and closed systems through permitted channels</li>
      </ul>
      <?php $bar($tl); ?>
      <p class="panel__more"><a class="text-link" href="<?php echo esc_url(home_url('/solutions/over-100/')); ?>">See all <?php echo (int) $tl['total']; ?> features</a></p>
    </div>
    <div class="panel"><h3>Start with</h3><p>A walkthrough of how it connects to your stack and your franchise agreement.</p>
      <ul class="ticks ticks--col"><li>Your systems and where each one fits</li><li>The data-access rights in your agreements</li><li>A recommended first step, with no obligation</li></ul><p class="panel__cta"><?php weam_cta('book', 'tier-large'); ?></p></div>
  </div>
</div></section>
