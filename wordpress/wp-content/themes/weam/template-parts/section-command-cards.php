<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-command-cards.php
 * DOES: Home section 4: the six productised command cards (what Weam does, grouped).
 * HOLDS: Loops weam_command_cards(); each card shows a headline KPI and four capabilities.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--butter" id="platform"><div class="wrap">
  <div class="sec__eyebrow">The platform</div>
  <h2>Six cards. Every finance job a franchise brand has.</h2>
  <div class="cards6">
    <?php foreach (weam_command_cards() as $c) : ?>
      <article class="card">
        <div class="card__mods"><?php echo esc_html($c['mods']); ?></div>
        <h3><?php echo esc_html($c['title']); ?></h3>
        <div class="card__kpi"><?php echo esc_html($c['kpi']); ?></div>
        <ul><?php foreach ($c['points'] as $p) : ?><li><?php echo esc_html($p); ?></li><?php endforeach; ?></ul>
      </article>
    <?php endforeach; ?>
  </div>
</div></section>
