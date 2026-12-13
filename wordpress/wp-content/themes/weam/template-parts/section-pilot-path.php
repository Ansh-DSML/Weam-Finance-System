<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-pilot-path.php
 * DOES: Home section 8: the four-step pilot, the low-risk way in, so the second call to action feels small.
 * HOLDS: Four step cards. Durations are never stated (docs/CLAIMS_REGISTER.md): the timeline is confirmed on the first call.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--deep" id="pilot"><div class="wrap">
  <div class="sec__head">
    <h2>Want proof first? Start with a pilot.</h2>
    <p class="sec__lead">Three to five locations, read-only, and your own variance report at the end.</p>
  </div>
  <div class="steps">
    <div class="step"><h3>Connect</h3><p>Read-only links to three to five locations.</p></div>
    <div class="step"><h3>Back-fill</h3><p>Pull history so there is something to reconcile.</p></div>
    <div class="step"><h3>Reconcile</h3><p>Three-way match against jobs and deposits.</p></div>
    <div class="step"><h3>Report</h3><p>A findings report you can hand to your CFO.</p></div>
  </div>
  <p class="ctas ctas--start"><?php weam_ctas('pilot-path'); ?></p>
</div></section>
