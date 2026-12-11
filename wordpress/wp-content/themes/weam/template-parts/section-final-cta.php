<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-final-cta.php
 * DOES: Home section 10: the closing banner with the two paths (fastest proof, custom walkthrough).
 * HOLDS: Headline and the two CTAs.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--coral" id="start"><div class="wrap" style="text-align:center">
  <h2>Stop reconciling in spreadsheets.</h2>
  <p class="sec__lead" style="margin-left:auto;margin-right:auto">Pick the fastest proof, or walk us through your franchise agreement and stack.</p>
  <p style="margin-top:28px;display:flex;gap:16px;justify-content:center;flex-wrap:wrap"><?php weam_ctas('final'); ?></p>
</div></section>
