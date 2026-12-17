<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/plan-scenes-large.php
 * DOES: The three scenes of the "over 100 locations" plan page: the problem (a field of dots, one per location, that a review team with fixed hours can only light up in part), the fix (a ranked list that
 *       sorts itself so the exceptions rise to the top, each with an owner) and the result (a dial showing how many minutes each flagged location gets once every location is checked for the team).
 * HOLDS: Prints three sections (#problem, #fix, #result) from $args['d'] (weam_page_data) and inc/plan-data.php. Finished in the HTML: the default sentence, the ranked rows in their final order, the dial's
 *       default reading. plan-large.js draws the dots on a canvas, replays the sort when the list is first seen, and recomputes when a visitor changes a number. The review numbers are assumptions chosen by us
 *       (docs/CLAIMS_REGISTER.md row 48); the ranked units are demo data (row 49).
 */
defined('ABSPATH') || exit;
$d = $args['d'] ?? [];
$a = weam_attention_defaults();
$r = weam_attention($a['locations'], $a['people'], $a['hours'], $a['minutes'], $a['flag']);
[$gv, $m1x, $m1y, $m2x, $m2y] = weam_gauge_geometry($r['each'], $a['minutes']);
?>
<section class="sec sec--tint scene scene--att" id="problem" aria-labelledby="att-h"><div class="wrap">
  <div class="sec__head" data-lag>
    <p class="scene__tag">The problem</p>
    <h2 id="att-h"><?php echo esc_html($d['pain_h'] ?? ''); ?></h2>
    <p class="sec__lead"><?php echo esc_html($d['pain_lead'] ?? ''); ?></p>
  </div>
  <div class="att" data-scene data-att data-loc="<?php echo (int) $a['locations']; ?>" data-people="<?php echo (int) $a['people']; ?>" data-hours="<?php echo (int) $a['hours']; ?>" data-min="<?php echo (int) $a['minutes']; ?>" data-flag="<?php echo (int) $a['flag']; ?>">
    <div class="att__ctl" data-att-ctl hidden>
      <label class="bill__lab" for="att-loc"><span>Locations</span><output for="att-loc" data-att-out="loc"><?php echo (int) $a['locations']; ?></output></label>
      <input class="rng" id="att-loc" type="range" min="100" max="1000" step="10" value="<?php echo (int) $a['locations']; ?>" data-att-in="loc">
      <div class="att__nums">
        <label><span>Reviewers</span><input type="number" min="1" max="50" step="1" inputmode="numeric" value="<?php echo (int) $a['people']; ?>" data-att-in="people"></label>
        <label><span>Review hours each, a month</span><input type="number" min="1" max="160" step="1" inputmode="numeric" value="<?php echo (int) $a['hours']; ?>" data-att-in="hours"></label>
        <label><span>Minutes for a proper look</span><input type="number" min="5" max="240" step="5" inputmode="numeric" value="<?php echo (int) $a['minutes']; ?>" data-att-in="min"></label>
      </div>
    </div>
    <figure class="att__field" data-att-field>
      <canvas class="att__cv" width="720" height="360" role="img" aria-label="<?php echo esc_attr(sprintf('%d dots, one for each location. %d are reviewed this month and %d are not.', $a['locations'], $r['seen'], $r['missed'])); ?>"></canvas>
      <figcaption class="att__key"><span class="att__k att__k--seen">Gets a proper look</span><span class="att__k att__k--miss">Not reviewed</span></figcaption>
    </figure>
    <p class="att__out" aria-live="polite">With <b data-att-people><?php echo (int) $a['people']; ?></b> <span data-att-ppl>reviewers</span> at <b data-att-hours><?php echo (int) $a['hours']; ?></b> hours each, <b data-att-seen><?php echo (int) $r['seen']; ?></b> of <b data-att-loc><?php echo (int) $a['locations']; ?></b> locations get a <b data-att-min><?php echo (int) $a['minutes']; ?></b> minute look each month. <span data-att-tail><b class="att__miss" data-att-missed><?php echo (int) $r['missed']; ?></b> get none.</span></p>
    <ul class="scene__list">
      <?php foreach ($d['pain'] ?? [] as $line) : ?><li><?php echo esc_html($line); ?></li><?php endforeach; ?>
    </ul>
    <p class="att__note">Review numbers are assumptions set by us, not measurements. Use yours.</p>
  </div>
</div></section>

<section class="sec sec--paper scene scene--rank" id="fix" aria-labelledby="rank-h"><div class="wrap">
  <div class="sec__head" data-lag>
    <p class="scene__tag">The fix</p>
    <h2 id="rank-h"><?php echo esc_html($d['gets_h'] ?? ''); ?></h2>
    <p class="sec__lead"><?php echo esc_html($d['gets_lead'] ?? ''); ?></p>
  </div>
  <div class="rankrow">
    <figure class="rank" data-scene data-rank>
      <figcaption class="rank__cap">Eight example units after the match, worst first. Demo data, not customer results.</figcaption>
      <ol class="rank__list">
        <?php foreach (weam_rank_rows() as [$unit, $what, $w, $owner, $from]) : $flag = $w > 0; ?>
          <li class="rank__row<?php echo $flag ? ' is-gap' : ''; ?>" data-from="<?php echo (int) $from; ?>">
            <span class="rank__unit"><?php echo esc_html($unit); ?></span>
            <svg class="rank__bar" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true" focusable="false"><rect class="rank__fill" width="<?php echo (int) $w; ?>" height="10"/></svg>
            <span class="rank__what"><?php echo $flag ? '<b>Gap found</b> ' . esc_html($what) : esc_html($what); ?></span>
            <?php if ($owner !== '') : ?><span class="rank__own"><?php echo esc_html($owner); ?></span><?php endif; ?>
          </li>
        <?php endforeach; ?>
      </ol>
    </figure>
    <ul class="gets">
      <?php foreach ($d['gets'] ?? [] as [$h, $x]) : ?><li><h3><?php echo esc_html($h); ?></h3><p><?php echo esc_html($x); ?></p></li><?php endforeach; ?>
    </ul>
  </div>
</div></section>

<section class="sec sec--yellow scene scene--gauge" id="result" aria-labelledby="gauge-h"><div class="wrap">
  <div class="sec__head" data-lag>
    <p class="scene__tag">The result</p>
    <h2 id="gauge-h"><?php echo esc_html($d['result_h'] ?? ''); ?></h2>
    <p class="sec__lead"><?php echo esc_html($d['result_lead'] ?? ''); ?></p>
  </div>
  <div class="gauge" data-scene data-gauge data-flag="<?php echo (int) $a['flag']; ?>">
    <figure class="gauge__dial">
      <svg class="gauge__svg" viewBox="0 0 200 200" role="img" aria-label="<?php echo esc_attr(sprintf('A dial. With every location checked, your review time goes to the %d locations that need a person: %d minutes each.', $r['flagged'], $r['each'])); ?>" focusable="false">
        <path class="gauge__track" d="M 33.53 166.47 A 94 94 0 1 1 166.47 166.47" pathLength="100"/>
        <path class="gauge__arc" d="M 33.53 166.47 A 94 94 0 1 1 166.47 166.47" pathLength="100" stroke-dasharray="<?php echo esc_attr($gv); ?> 100" data-gauge-arc/>
        <line class="gauge__mark" x1="<?php echo esc_attr($m1x); ?>" y1="<?php echo esc_attr($m1y); ?>" x2="<?php echo esc_attr($m2x); ?>" y2="<?php echo esc_attr($m2y); ?>" data-gauge-mark/>
      </svg>
      <figcaption class="gauge__mid"><b data-gauge-v><?php echo (int) $r['each']; ?></b><span>minutes for each location that needs a person</span></figcaption>
    </figure>
    <div class="gauge__side">
      <p class="gauge__line">Every location is checked: <b data-gauge-chk><?php echo (int) $a['locations']; ?> of <?php echo (int) $a['locations']; ?></b></p>
      <p class="gauge__line">Your review hours go to the <b data-gauge-n><?php echo (int) $r['flagged']; ?></b> that have a gap, not spread across <b data-gauge-loc><?php echo (int) $a['locations']; ?></b>.</p>
      <div class="gauge__ctl" data-gauge-ctl hidden>
        <label class="bill__lab" for="gauge-flag"><span>Locations with a gap, each month</span><output for="gauge-flag" data-gauge-flag><?php echo (int) $a['flag']; ?>%</output></label>
        <input class="rng" id="gauge-flag" type="range" min="5" max="25" step="1" value="<?php echo (int) $a['flag']; ?>" data-gauge-range>
      </div>
      <p class="att__note">The share with a gap is our assumption, not a measurement. Same review hours as above.</p>
      <p class="scene__go"><a class="go" href="#start">See how it starts</a></p>
    </div>
  </div>
</div></section>
