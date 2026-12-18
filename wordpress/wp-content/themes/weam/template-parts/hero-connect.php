<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/hero-connect.php
 * DOES: Prints the home hero as a before and an after, inside one big rounded yellow box that sits on the white page (not the whole screen). Before: seven tool logos as liquid glass tiles floating
 *       over an eased yellow gradient with grain (no picture), a pain headline and a Connect button. After (on press): the logos shake and fly to one point, and the royalty statement, a frosted glass slip, opens
 *       from that point like a lens and builds on demo data.
 * HOLDS: Markup only. The headline and the subtitle each hold two texts (hl__b before, hl__a after) in wrappers whose height swaps with the state, so there is never an empty gap under the shorter one. Data comes from inc/hero-data.php and weam_demo_match(); the look and the sequence from assets/css/hero.css (CSS only); the Connect and "See it before" button,
 *       the screen-reader messages and the funnel events from assets/js/hero.js. Both calls to action sit in the page flow from the first paint and are never behind the animation.
 *       Without script a noscript stylesheet (hero-nojs.css) shows the finished after state, so nobody is left with a button that does nothing.
 */
defined('ABSPATH') || exit;
$m    = weam_demo_match();
$usd  = static fn (int $n): string => '$' . number_format($n);
$rows = weam_hero_rows();
$src  = weam_hero_sources();
$gi   = 0;                                                      // the row the hand-drawn ring goes round: the first unit with a gap
foreach ($rows as $k => $r) { if ($r['gap'] > 0) { $gi = (int) $k; break; } }
$sum  = sprintf('Demo result: %s has a gap of %s. At a 6 percent royalty, %s is owed. The exception goes to its owner.', 'Unit 41', $usd($m['gap']), $usd($m['royalty']));
?>
<section class="hero is-before" data-weam-hero aria-labelledby="hero-title">
  <noscript><link rel="stylesheet" href="<?php echo esc_url(get_theme_file_uri('assets/css/hero-nojs.css') . '?ver=' . weam_asset_ver('css/hero-nojs.css')); ?>"></noscript>
  <?php /* the hero's background is a field of small dots on a grid (a ledger, not a picture): they light up under the pointer, a pale wave audits the field now and then, and pressing Connect sends one ring of red through it. Drawn by home.js on this canvas; without script or with reduced motion it is the plain grid, and with neither it is black. */ ?>
  <canvas class="hero__field" data-field aria-hidden="true"></canvas>
  <div class="hero__box" data-hero-box>
  <div class="hero__in">
    <div class="hero__copy">
      <h1 id="hero-title" class="hl"><span class="hl__b"><span class="hl__x">Every tool tells a different story.</span></span> <span class="hl__a"><span class="hl__x">Stop losing royalty you never see.</span></span></h1>
      <p class="hero__sub hl"><span class="hl__b"><span class="hl__x">Your job system, your books and your bank each keep their own count, and the royalty gap hides in between. Press connect and watch them line up.</span></span> <span class="hl__a"><span class="hl__x">weam|FinanceOS is a finance service for franchise and multi-location brands. We connect the tools you already run, match every location to its bank deposits and give each gap a named owner.</span></span></p>
      <div class="hero__cta"><?php weam_ctas('hero'); ?></div>
      <ul class="hero__facts">
        <li>Read-only connections</li>
        <li>Every gap gets an owner</li>
        <li>People approve the money</li>
        <li>Every step is logged</li>
      </ul>
    </div>

    <div class="stage" data-hero-stage>
      <div class="stage__frame">
      <figure class="stmt" data-hero-console data-summary="<?php echo esc_attr($sum); ?>">
        <div class="stmt__bar"><span class="stmt__title">Royalty statement</span><span class="stmt__tag">Demo data</span></div>
        <ul class="stmt__sources" aria-label="Tools read in this example">
          <?php foreach ($src as $i => $t) :
              $logo = weam_logo_url('tools', $t['slug']); ?>
            <li class="src" style="--i:<?php echo (int) $i; ?>"><?php if ($logo) : ?><img src="<?php echo esc_url($logo); ?>" alt="<?php echo esc_attr($t['name']); ?>" height="30" loading="eager"><?php else : ?><?php echo esc_html($t['name']); ?><?php endif; ?></li>
          <?php endforeach; ?>
        </ul>
        <div class="stmt__body" style="--g:<?php echo (int) $gi; ?>">
          <span class="stmt__scan" aria-hidden="true"></span>
          <table class="stmt__table">
            <caption class="sr-only">Reported, recorded and deposited sales for three units, with the result of the match</caption>
            <thead><tr><th scope="col">Unit</th><th scope="col">Reported</th><th scope="col">Recorded</th><th scope="col">Deposited</th><th scope="col">Result</th></tr></thead>
            <tbody>
              <?php foreach ($rows as $i => $r) : $gap = $r['gap'] > 0; ?>
                <tr style="--i:<?php echo (int) $i; ?>"<?php echo $gap ? ' class="row--gap"' : ''; ?>>
                  <th scope="row"><?php echo esc_html($r['unit']); ?></th>
                  <td><?php echo esc_html($usd($r['reported'])); ?></td>
                  <td><?php echo esc_html($usd($r['recorded'])); ?></td>
                  <td><?php echo esc_html($usd($r['deposits'])); ?></td>
                  <td><span class="res res--<?php echo $gap ? 'gap' : 'ok'; ?>"><?php echo $gap ? 'Gap found' : 'Matched'; ?></span></td>
                </tr>
              <?php endforeach; ?>
            </tbody>
          </table>
          <svg class="stmt__ring" viewBox="0 0 320 64" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path d="M40 14C90 4 230 2 292 14C318 20 316 46 286 52C230 62 90 62 36 54C6 48 8 20 44 12C70 8 110 6 150 6"/></svg>
        </div>
        <p class="stmt__flag"><b><?php echo esc_html($usd($m['gap'])); ?> unreported at Unit 41.</b> <span>Royalty owed at 6%: <?php echo esc_html($usd($m['royalty'])); ?>. Sent to its owner.</span></p>
        <figcaption class="stmt__foot">Reported by the franchisee, recorded in the job system, deposited at the bank. Made-up figures.</figcaption>
      </figure>

      <div class="before" data-hero-before>
        <ul class="tools" aria-hidden="true">
          <?php foreach ($src as $i => $t) :
              $logo = weam_logo_url('tools', $t['slug']); ?>
            <li class="tool" style="--x:<?php echo (int) $t['x']; ?>;--y:<?php echo (int) $t['y']; ?>;--r:<?php echo (int) $t['r']; ?>;--i:<?php echo (int) $i; ?>"><?php if ($logo) : ?><img src="<?php echo esc_url($logo); ?>" alt="" height="44" loading="eager"><?php else : ?><span><?php echo esc_html($t['name']); ?></span><?php endif; ?></li>
          <?php endforeach; ?>
        </ul>
      </div>
      </div>

      <div class="stage__bar">
        <button type="button" class="connect" data-hero-connect><span class="connect__dot" aria-hidden="true"></span><span data-hero-label>Connect your tools</span></button>
      </div>
    </div>
    <span class="sr-only" role="status" aria-live="polite" data-hero-announce></span>
  </div>
  </div>
</section>
