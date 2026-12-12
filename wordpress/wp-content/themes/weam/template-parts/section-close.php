<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-close.php
 * DOES: The closing band at the foot of an inner page: a short heading, one line of reassurance and the two CTAs.
 * HOLDS: Args: h2, lede, where (the tracking label passed to weam_ctas), eyebrow. Dark ink band, centred.
 */
defined('ABSPATH') || exit;
$a = wp_parse_args($args ?? [], ['h2' => 'See it on your numbers', 'lede' => 'Pick the fastest proof, or walk us through your franchise agreement and stack.', 'where' => 'close', 'eyebrow' => 'Next step']);
?>
<section class="sec sec--close"><div class="wrap">
  <div class="sec__eyebrow sec__eyebrow--center"><?php echo esc_html($a['eyebrow']); ?></div>
  <h2><?php echo esc_html($a['h2']); ?></h2>
  <p class="sec__lead"><?php echo esc_html($a['lede']); ?></p>
  <p class="ctas"><?php weam_ctas($a['where']); ?></p>
</div></section>
