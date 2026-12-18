<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-marquee.php
 * DOES: The drum roll before the footer on the home page: the four promises from the hero (the same four lines as the hero's fact pills), set very large in two rows that run in opposite directions, one solid and one outline. A small red ring
 *       sits between the promises. home.js makes the rows speed up while the visitor scrolls and stops them when they are off screen; without script or with reduced motion they stand still and read as two lines.
 * HOLDS: One list of the four promises, printed twice in each row so the loop has no gap (the second copy is hidden from screen readers, and a screen-reader-only sentence says the four once).
 */
defined('ABSPATH') || exit;
$promises = ['Read-only connections', 'Every gap gets an owner', 'People approve the money', 'Every step is logged'];
$half = static function () use ($promises): void {
    foreach ($promises as $p) {
        echo '<span class="marquee__item">' . esc_html($p) . '</span><i class="marquee__ring"></i>';
    }
};
?>
<section class="marquee" data-marquee aria-label="Our four promises">
  <p class="sr-only"><?php echo esc_html(implode('. ', $promises)); ?>.</p>
  <div class="marquee__row marquee__row--roman" aria-hidden="true"><div class="marquee__track"><?php $half(); $half(); ?></div></div>
  <div class="marquee__row marquee__row--italic" aria-hidden="true"><div class="marquee__track"><?php $half(); $half(); ?></div></div>
</section>
