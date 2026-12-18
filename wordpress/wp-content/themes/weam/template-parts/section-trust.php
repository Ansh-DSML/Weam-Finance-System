<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-trust.php
 * DOES: Home section 10: objection killers, three trust pillars about AI guardrails and audit readiness.
 * HOLDS: Reads weam_trust_pillars(), then links to the Security and audit page.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--cream" id="trust"><div class="wrap">
  <div class="sec__head" data-lag>
    <h2>AI drafts. People approve.</h2>
    <p class="sec__lead">Money never moves on software alone, and every figure traces back to its source.</p>
  </div>
  <div class="cards6">
    <?php foreach (weam_trust_pillars() as $p) : ?>
      <article class="card"><h3><?php echo esc_html($p[0]); ?></h3><p><?php echo esc_html($p[1]); ?></p></article>
    <?php endforeach; ?>
  </div>
  <p class="more"><a class="go" href="<?php echo esc_url(home_url('/security/')); ?>">How approvals, logs and data handling work</a></p>
</div></section>
