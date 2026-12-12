<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-trust.php
 * DOES: Home section 8: objection killers, three trust pillars about AI guardrails and audit readiness.
 * HOLDS: Reads weam_trust_pillars(), then links to the Security and audit page.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--wine" id="trust"><div class="wrap">
  <div class="sec__eyebrow">Built for audit</div>
  <h2>AI that drafts. People who approve.</h2>
  <div class="cards6">
    <?php foreach (weam_trust_pillars() as $p) : ?>
      <article class="card" data-rise><h3><?php echo esc_html($p[0]); ?></h3><ul class="ticks ticks--col"><?php foreach (weam_sentences($p[1]) as $b) : ?><li><?php echo esc_html($b); ?></li><?php endforeach; ?></ul></article>
    <?php endforeach; ?>
  </div>
  <p class="more"><a href="<?php echo esc_url(home_url('/security/')); ?>">How approvals, logs and data handling work</a></p>
</div></section>
