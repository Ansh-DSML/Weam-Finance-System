<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-how.php
 * DOES: Home section 4: how the service works in three moves (connect, match, assign), stacked one under the other on a dark band, each beside a computer screen (on a yellow panel) that shows that move.
 * HOLDS: Reads weam_how_steps() and prints one row per step: the step (number, title, sentence) and template-parts/step-screen.php with the kind for that step. The screens are drawings in the site's
 *       colours, not pictures to supply: nothing here waits for a file. Each screen draws in once when it is first seen (see sections.css); without script or with reduced motion it is simply there.
 */
defined('ABSPATH') || exit;
$kinds = ['connect', 'match', 'assign']; ?>
<section class="sec sec--ink" id="how"><div class="wrap">
  <div class="sec__head" data-lag>
    <h2>Three moves. Nothing to rip out.</h2>
    <p class="sec__lead">We do the set-up. Your systems keep running while we work.</p>
  </div>
  <div class="how">
    <?php foreach (weam_how_steps() as $i => [$h, $t]) : ?>
      <div class="how__row">
        <div class="step"><h3><?php echo esc_html($h); ?></h3><p><?php echo esc_html($t); ?></p></div>
        <figure class="screen" data-reveal data-tilt><?php get_template_part('template-parts/step-screen', null, ['kind' => $kinds[$i] ?? '']); ?></figure>
      </div>
    <?php endforeach; ?>
  </div>
</div></section>
