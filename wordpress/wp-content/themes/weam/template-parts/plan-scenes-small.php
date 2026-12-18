<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/plan-scenes-small.php
 * DOES: The three scenes of the "up to 100 locations" plan page: the problem (the four problem lines with a small animated icon each, and a printed receipt of what a stack of separate tools costs for your number of locations;
 *       the year is twelve monthly sheets stacking up behind it, so the total is plainly twelve times the month), the fix (every pair of tools is a place two numbers can disagree, and they fold into one set of books) and
 *       the result (a before and after board: one row per change, the old word on the left, an arrow, the new word on the right, every chip the same size).
 * HOLDS: Prints three sections (#problem, #fix, #result) from $args['d'] (weam_page_data) and inc/plan-data.php. The page is printed finished: the default receipt, the default connection count and the
 *       "after" side of every row are already in the HTML, and plan-small.js only replays them when the section is first seen and recomputes when a visitor moves a slider. The money figures live only inside the
 *       receipt (docs/CLAIMS_REGISTER.md rows 46 and 47; the footer says once that figures are examples). No inline style: the stagger numbers and the default ring positions are in plans.css, and plan-small.js sets them for any other tool count.
 */
defined('ABSPATH') || exit;
$d     = $args['d'] ?? [];
$tools = weam_stack_tools();
$loc   = weam_stack_default_locations();
$bill  = weam_stack_total($loc);
$k     = weam_mesh_default_tools();
$names = weam_mesh_names();
$pairs = weam_mesh_pairs($k);
?>
<section class="sec sec--yellow scene scene--bill" id="problem" aria-labelledby="bill-h"><div class="wrap">
  <div class="sec__head" data-lag>
    <p class="scene__tag">The problem</p>
    <h2 id="bill-h"><?php echo esc_html($d['pain_h'] ?? ''); ?></h2>
    <p class="sec__lead"><?php echo esc_html($d['pain_lead'] ?? ''); ?></p>
  </div>
  <div class="bill" data-scene data-bill data-loc="<?php echo (int) $loc; ?>">
    <div class="bill__side">
      <ul class="pain" data-play>
        <?php foreach ($d['pain'] ?? [] as $i => $line) : ?>
          <li class="pain__i"><span class="pain__ic"><?php echo weam_pain_icon('small', $i); ?></span><p><?php echo esc_html($line); ?></p></li>
        <?php endforeach; ?>
      </ul>
      <div class="bill__ctl" data-bill-ctl hidden>
        <label class="bill__lab" for="bill-loc"><span>Locations</span><output for="bill-loc" data-bill-loc><?php echo (int) $loc; ?></output></label>
        <input class="rng" id="bill-loc" type="range" min="5" max="100" step="1" value="<?php echo (int) $loc; ?>" data-bill-range>
        <details class="bill__edit">
          <summary>Use your own prices</summary>
          <div class="bill__prices">
            <?php foreach ($tools as [$key, $label, $price]) : ?>
              <label class="bill__price"><span><?php echo esc_html($label); ?></span><span class="bill__in">$<input type="number" min="0" max="999" step="1" inputmode="numeric" value="<?php echo (int) $price; ?>" data-bill-price="<?php echo esc_attr($key); ?>" aria-label="<?php echo esc_attr($label . ', dollars per location per month'); ?>"></span></label>
            <?php endforeach; ?>
          </div>
        </details>
      </div>
    </div>
    <div class="rcpt">
      <div class="rcpt__printer" aria-hidden="true"><span class="rcpt__slot"></span></div>
      <div class="rcpt__feed">
        <div class="rcpt__sheet"><div class="rcpt__sheets" aria-hidden="true"><?php for ($m = 1; $m <= 11; $m++) { echo '<i></i>'; } ?></div><div class="rcpt__paper mono" role="group" aria-label="A printed receipt: what six kinds of tool cost each month at <?php echo (int) $loc; ?> locations, with example prices">
          <p class="rcpt__head"><span>Monthly bill</span><span><b data-bill-loc><?php echo (int) $loc; ?></b> locations</span></p>
          <ol class="rcpt__lines">
            <?php foreach ($tools as [$key, $label]) : ?>
              <li><span class="rcpt__name"><?php echo esc_html($label); ?></span><span class="rcpt__lead" aria-hidden="true"></span><b class="rcpt__sum" data-bill-sum="<?php echo esc_attr($key); ?>"><?php echo esc_html(weam_usd($bill['lines'][$key])); ?></b></li>
            <?php endforeach; ?>
          </ol>
          <p class="rcpt__tot"><span>Each month</span><b data-bill-month><?php echo esc_html(weam_usd($bill['month'])); ?></b></p>
          <div class="rcpt__yr">
            <p class="rcpt__yl"><span>Each year</span><em class="rcpt__x" data-months>12 months</em></p>
            <b class="odo" data-odo><?php echo esc_html(weam_usd($bill['year'])); ?></b>
          </div>
        </div></div>
      </div>
    </div>
  </div>
</div></section>

<section class="sec sec--cream scene scene--mesh" id="fix" aria-labelledby="mesh-h"><div class="wrap">
  <div class="sec__head" data-lag>
    <p class="scene__tag">The fix</p>
    <h2 id="mesh-h"><?php echo esc_html($d['gets_h'] ?? ''); ?></h2>
    <p class="sec__lead"><?php echo esc_html($d['gets_lead'] ?? ''); ?></p>
  </div>
  <div class="meshrow">
    <figure class="mesh is-one" data-scene data-mesh data-k="<?php echo (int) $k; ?>">
      <div class="mesh__stage" role="img" aria-label="<?php echo esc_attr(sprintf('%d tools drawn in a ring, with a line between every pair: %d connections where two numbers can disagree. They fold into one system in the middle, with no connections left to keep in step.', $k, $pairs)); ?>">
        <svg class="mesh__svg" viewBox="0 0 100 100" aria-hidden="true" focusable="false">
          <g class="mesh__edges">
            <?php for ($i = 0; $i < $k; $i++) { for ($j = $i + 1; $j < $k; $j++) { [$x1, $y1] = weam_mesh_point($i, $k); [$x2, $y2] = weam_mesh_point($j, $k); ?>
              <line class="mesh__edge" pathLength="1" x1="<?php echo esc_attr($x1); ?>" y1="<?php echo esc_attr($y1); ?>" x2="<?php echo esc_attr($x2); ?>" y2="<?php echo esc_attr($y2); ?>"/>
            <?php } } ?>
          </g>
          <g class="mesh__spokes">
            <?php for ($i = 0; $i < $k; $i++) { [$x1, $y1] = weam_mesh_point($i, $k); ?>
              <line class="mesh__spoke" pathLength="1" x1="<?php echo esc_attr($x1); ?>" y1="<?php echo esc_attr($y1); ?>" x2="50" y2="50"/>
            <?php } ?>
          </g>
        </svg>
        <ul class="mesh__nodes" aria-hidden="true">
          <?php for ($i = 0; $i < $k; $i++) { ?>
            <li class="mesh__node"><?php echo esc_html($names[$i]); ?></li>
          <?php } ?>
        </ul>
        <div class="mesh__core" aria-hidden="true"><b>weam|FinanceOS</b><span>One set of books</span></div>
      </div>
      <figcaption class="mesh__cap">
        <p class="mesh__count"><b data-mesh-n>0</b> <span data-mesh-label>connections to keep in step. One set of books.</span></p>
        <div class="mesh__ctl" data-mesh-ctl hidden>
          <label class="bill__lab" for="mesh-k"><span>Tools in your stack</span><output for="mesh-k" data-mesh-k><?php echo (int) $k; ?></output></label>
          <input class="rng" id="mesh-k" type="range" min="3" max="9" step="1" value="<?php echo (int) $k; ?>" data-mesh-range>
          <button type="button" class="btn btn--outline btn--sm" data-mesh-toggle>Show the tools again</button>
        </div>
      </figcaption>
    </figure>
    <ul class="gets">
      <?php foreach ($d['gets'] ?? [] as [$h, $x]) : ?><li><h3><?php echo esc_html($h); ?></h3><p><?php echo esc_html($x); ?></p></li><?php endforeach; ?>
    </ul>
  </div>
</div></section>

<section class="sec sec--paper scene scene--flap" id="result" aria-labelledby="flap-h"><div class="wrap">
  <div class="sec__head" data-lag>
    <p class="scene__tag">The result</p>
    <h2 id="flap-h"><?php echo esc_html($d['result_h'] ?? ''); ?></h2>
    <p class="sec__lead"><?php echo esc_html($d['result_lead'] ?? ''); ?></p>
  </div>
  <div class="flap" data-scene data-flap role="list" aria-label="What changes once one system runs the finance work">
    <div class="flap__head" aria-hidden="true"><span></span><span>Today</span><span></span><span>With one system</span></div>
    <?php foreach (weam_flap_rows() as [$label, $before, $after]) : ?>
      <div class="flap__row" role="listitem">
        <span class="flap__lab"><?php echo esc_html($label); ?></span>
        <span class="flap__a"><?php echo esc_html($before); ?></span>
        <svg class="flap__arrow" viewBox="0 0 48 14" aria-hidden="true" focusable="false"><path d="M2 7h40M35 1l8 6-8 6" pathLength="1"/></svg><span class="sr-only"> becomes </span>
        <span class="flap__b"><?php echo esc_html($after); ?></span>
      </div>
    <?php endforeach; ?>
  </div>
  <p class="scene__go"><a class="go" href="#start">See how the pilot starts</a></p>
</div></section>
