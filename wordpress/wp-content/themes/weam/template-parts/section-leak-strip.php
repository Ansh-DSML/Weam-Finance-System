<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-leak-strip.php
 * DOES: Home section 2: the numeric pain strip (loss-aversion hook) in three stat cards.
 * HOLDS: Reads weam_leak_stats() and prints the cards with their footnotes.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--white" id="leak"><div class="wrap">
  <div class="sec__eyebrow">The spreadsheet trap</div>
  <h2>Where franchise money goes missing</h2>
  <p class="sec__lead">Royalties are paid on what franchisees report. Nobody checks the report against the jobs and the deposits until it is too late.</p>
  <div class="stats">
    <?php foreach (weam_leak_stats() as $s) : ?>
      <div class="stat" data-rise><b><?php echo esc_html($s['big']); ?></b><h3><?php echo esc_html($s['title']); ?></h3><small><?php echo esc_html($s['note']); ?></small></div>
    <?php endforeach; ?>
  </div>
</div></section>
