<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/plan-scenes-large.php
 * DOES: The three scenes of the "over 100 locations" plan page: the problem (looking at every location by hand: how many hours that is, whether your team has them, how many people it takes, and how much of the time lands
 *       on locations with nothing wrong), the fix (a ranked list that sorts itself so the exceptions rise to the top, each with an owner) and the result (a dial showing how many minutes each flagged location gets once
 *       every location is checked for the team).
 * HOLDS: Prints three sections (#problem, #fix, #result) from $args['d'] (weam_page_data) and inc/plan-data.php. Finished in the HTML: the default sentence, the two bars, the ranked rows in their final order, the dial's
 *       default reading. plan-large.js grows the bars when the scene is first seen, replays the sort when the list is first seen, and recomputes when a visitor changes a number. The review numbers are assumptions
 *       chosen by us (docs/CLAIMS_REGISTER.md row 48; the footer says once that figures are examples); the ranked units are demo data (row 49).
 */
defined('ABSPATH') || exit;
$d = $args['d'] ?? [];
$a = weam_attention_defaults();
$r = weam_attention($a['locations'], $a['people'], $a['hours'], $a['minutes'], $a['flag']);
[$gv, $m1x, $m1y, $m2x, $m2y] = weam_gauge_geometry($r['each'], $a['minutes']);
$span   = max(1, $r['need_hours'], $r['team_hours']);                           // the bars are drawn on the larger of the two, so both always fit
$w_need = round(min($r['need_hours'], $r['team_hours']) / $span * 100, 1);      // the hours the team really has, up to what is needed
$w_over = round(max(0, $r['need_hours'] - $r['team_hours']) / $span * 100, 1);  // the hours nobody has
$x_team = round($r['team_hours'] / $span * 100, 1);
$fl_h   = max(0, $r['need_hours'] - $r['idle_hours']);                          // hours on the locations that do have a gap
$w_flag = $r['need_hours'] > 0 ? round($fl_h / $r['need_hours'] * 100, 1) : 0;
$gap_w  = $r['need_hours'] > $r['team_hours'] ? ($r['need_hours'] - $r['team_hours']) . ' hours short' : ($r['team_hours'] - $r['need_hours']) . ' hours to spare';
?>
<section class="sec sec--cream scene scene--load" id="problem" aria-labelledby="att-h"><div class="wrap">
  <div class="sec__head" data-lag>
    <p class="scene__tag">The problem</p>
    <h2 id="att-h"><?php echo esc_html($d['pain_h'] ?? ''); ?></h2>
    <p class="sec__lead"><?php echo esc_html($d['pain_lead'] ?? ''); ?></p>
  </div>
  <div class="load" data-scene data-load data-loc="<?php echo (int) $a['locations']; ?>" data-people="<?php echo (int) $a['people']; ?>" data-hours="<?php echo (int) $a['hours']; ?>" data-min="<?php echo (int) $a['minutes']; ?>" data-flag="<?php echo (int) $a['flag']; ?>">
    <div class="load__side">
      <ul class="pain" data-play>
        <?php foreach ($d['pain'] ?? [] as $i => $line) : ?>
          <li class="pain__i"><span class="pain__ic"><?php echo weam_pain_icon('large', $i); ?></span><p><?php echo esc_html($line); ?></p></li>
        <?php endforeach; ?>
      </ul>
    </div>
    <div class="load__main">
      <div class="load__ctl" data-load-ctl hidden>
        <label class="bill__lab" for="load-loc"><span>Locations</span><output for="load-loc" data-load-out="loc"><?php echo (int) $a['locations']; ?></output></label>
        <input class="rng" id="load-loc" type="range" min="100" max="1000" step="10" value="<?php echo (int) $a['locations']; ?>" data-load-in="loc">
        <div class="load__nums">
          <label><span>Reviewers</span><input type="number" min="1" max="50" step="1" inputmode="numeric" value="<?php echo (int) $a['people']; ?>" data-load-in="people"></label>
          <label><span>Review hours each, a month</span><input type="number" min="1" max="160" step="1" inputmode="numeric" value="<?php echo (int) $a['hours']; ?>" data-load-in="hours"></label>
          <label><span>Minutes for a proper look</span><input type="number" min="5" max="240" step="5" inputmode="numeric" value="<?php echo (int) $a['minutes']; ?>" data-load-in="min"></label>
        </div>
      </div>
      <figure class="load__chart">
        <div class="load__row">
          <p class="load__cap"><span>Hours to look at every location by hand</span><b data-load-need><?php echo (int) $r['need_hours']; ?></b></p>
          <div class="load__bar">
            <svg viewBox="0 0 100 12" preserveAspectRatio="none" aria-hidden="true" focusable="false">
              <rect class="load__track" width="100" height="12"/>
              <g class="load__grow"><rect class="load__fill" data-load-fill width="<?php echo esc_attr((string) $w_need); ?>" height="12"/><rect class="load__over" data-load-over x="<?php echo esc_attr((string) $w_need); ?>" width="<?php echo esc_attr((string) $w_over); ?>" height="12"/></g>
              <rect class="load__tick" data-load-tick x="<?php echo esc_attr((string) max(0, $x_team - 0.4)); ?>" width="0.8" height="12"/>
            </svg>
          </div>
          <p class="load__sub"><span>Your team has <b data-load-team><?php echo (int) $r['team_hours']; ?></b> hours</span><span class="load__gap" data-load-gap><?php echo esc_html($gap_w); ?></span></p>
        </div>
        <div class="load__row">
          <p class="load__cap"><span>Where those hours go</span><b data-load-idlep><?php echo (int) $r['idle_hours']; ?> h</b></p>
          <div class="load__bar">
            <svg viewBox="0 0 100 12" preserveAspectRatio="none" aria-hidden="true" focusable="false">
              <rect class="load__idle" width="100" height="12"/>
              <g class="load__grow"><rect class="load__flag" data-load-flagbar x="0" width="<?php echo esc_attr((string) $w_flag); ?>" height="12"/></g>
            </svg>
          </div>
          <p class="load__sub"><span><i class="load__sw load__sw--gap"></i>Has a gap: <b data-load-gaph><?php echo (int) $fl_h; ?></b> h</span><span><i class="load__sw load__sw--ok"></i>Nothing wrong: <b data-load-idle><?php echo (int) $r['idle_hours']; ?></b> h</span></p>
        </div>
        <dl class="load__stats">
          <div><dt>People it takes to look at all <span data-load-loc><?php echo (int) $a['locations']; ?></span></dt><dd data-load-people><?php echo (int) $r['people_needed']; ?></dd></div>
          <div><dt>Hours a month spent on locations with nothing wrong</dt><dd data-load-idle2><?php echo (int) $r['idle_hours']; ?></dd></div>
        </dl>
        <figcaption class="sr-only" role="status" aria-live="polite" data-load-say>Looking at all <?php echo (int) $a['locations']; ?> locations by hand takes <?php echo (int) $r['need_hours']; ?> hours a month. Your <?php echo (int) $a['people']; ?> reviewers have <?php echo (int) $r['team_hours']; ?>. That takes <?php echo (int) $r['people_needed']; ?> people, and <?php echo (int) $r['idle_hours']; ?> of those hours go to locations with nothing wrong.</figcaption>
      </figure>
    </div>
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
      <figcaption class="rank__cap"><b>Exceptions</b><span>worst first</span></figcaption>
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
      <p class="gauge__line">A proper look takes <b data-gauge-look><?php echo (int) $a['minutes']; ?></b> minutes. That is the tick on the dial.</p>
      <div class="gauge__ctl" data-gauge-ctl hidden>
        <label class="bill__lab" for="gauge-flag"><span>Locations with a gap, each month</span><output for="gauge-flag" data-gauge-flag><?php echo (int) $a['flag']; ?>%</output></label>
        <input class="rng" id="gauge-flag" type="range" min="5" max="25" step="1" value="<?php echo (int) $a['flag']; ?>" data-gauge-range>
      </div>
      <p class="scene__go"><a class="go" href="#start">See how it starts</a></p>
    </div>
  </div>
</div></section>
