<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-pilot-path.php
 * DOES: Home section 7: the four-step pilot timeline that makes the second CTA feel low-risk.
 * HOLDS: Four step cards. Durations are placeholders to confirm (see docs/CLAIMS_REGISTER.md).
 */
defined('ABSPATH') || exit;
$show_ctas = ($args['ctas'] ?? true) !== false; ?>
<section class="sec sec--white" id="pilot"><div class="wrap">
  <div class="sec__eyebrow">The pilot</div>
  <h2>See your own variance report</h2>
  <div class="steps">
    <div class="step" data-rise><h3>Connect</h3><p>Read-only links to three to five locations.</p></div>
    <div class="step" data-rise><h3>Back-fill</h3><p>Pull history so there is something to reconcile.</p></div>
    <div class="step" data-rise><h3>Reconcile</h3><p>Three-way match against jobs and deposits.</p></div>
    <div class="step" data-rise><h3>Report</h3><p>A findings report you can hand to your CFO.</p></div>
  </div>
  <?php if ($show_ctas) : ?><p class="ctas ctas--start"><?php weam_ctas('pilot-path'); ?></p><?php endif; ?>
</div></section>
