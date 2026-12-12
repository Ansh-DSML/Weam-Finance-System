<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-command-cards.php
 * DOES: Home section 4: the six productised command cards (what Weam does, grouped).
 * HOLDS: Loops weam_command_cards(); each card shows a headline KPI and its capabilities, and links to its product page when one is set.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--white" id="platform"><div class="wrap">
  <div class="sec__eyebrow">The platform</div>
  <h2>Six cards. Every finance job a franchise brand has.</h2>
  <div class="cards6">
    <?php foreach (weam_command_cards() as $ci => $c) : ?>
      <article data-rise class="card<?php echo $c['url'] ? ' card--link' : ''; ?>" id="card-<?php echo esc_attr($c['slug']); ?>">
        <div class="card__mods"><?php echo esc_html($c['mods']); ?></div>
        <h3><?php echo esc_html($c['title']); ?></h3>
        <div class="card__kpi"><?php echo esc_html($c['kpi']); ?></div>
        <?php echo weam_card_chart($ci); ?>
        <ul><?php foreach ($c['points'] as $p) : ?><li><?php echo esc_html($p); ?></li><?php endforeach; ?></ul>
        <?php if ($c['url']) : ?><a class="card__link" href="<?php echo esc_url(home_url($c['url'])); ?>">See how it works<span class="sr-only"> for <?php echo esc_html($c['title']); ?></span></a><?php endif; ?>
      </article>
    <?php endforeach; ?>
  </div>
  <p class="sec__note" data-legal="examples">Figures on the cards are examples from demo data, not customer results.</p>
</div></section>
