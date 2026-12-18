<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-paths.php
 * DOES: Prints the two plan cards: up to 100 locations, and over 100 locations. Used right under the hero, on the cream page (no box, no colour of its own) so the page does not open with two yellow blocks in a row.
 * HOLDS: Two separate cards (never tabs, never a table), each told in three short lines (the problem at that size, the fix, the result) and with one link to its own plan page, where each line becomes an animated
 *       scene. tiers.js marks the card that fits the visitor's size. The lines make no claim about a customer: no figure, no percent (docs/CLAIMS_REGISTER.md row 37).
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--cream" id="scale"><div class="wrap">
  <div class="sec__head" data-lag>
    <h2>Pick your size. See your plan.</h2>
    <p class="sec__lead">Two plans for two kinds of network. Each stands on its own, so you only read the one that is yours.</p>
  </div>
  <div class="paths">
    <article class="path" id="path-small" data-path="small" data-tilt>
      <span class="path__tag">Up to 100 locations</span>
      <h3>We run your whole finance system</h3>
      <dl class="path__story">
        <div><dt>Problem</dt><dd>A new tool for every new problem, and a subscription for each.</dd></div>
        <div><dt>Fix</dt><dd>One ledger with royalty, fund and risk checks, set up early.</dd></div>
        <div><dt>Result</dt><dd>Each new location joins one system, not another tool.</dd></div>
      </dl>
      <p class="path__facts"><span>Starts with<b>a pilot</b></span><span>Needs<b>3 to 5 locations</b></span></p>
      <div class="path__cta"><a class="go" href="<?php echo esc_url(home_url('/solutions/up-to-100-locations/')); ?>">See the plan for up to 100 locations</a></div>
    </article>
    <article class="path" id="path-large" data-path="large" data-tilt>
      <span class="path__tag">Over 100 locations</span>
      <h3>We sit on top of what you run</h3>
      <dl class="path__story">
        <div><dt>Problem</dt><dd>Past 100 locations nobody can look closely at every one.</dd></div>
        <div><dt>Fix</dt><dd>A layer on the systems you keep that checks every location against its deposits.</dd></div>
        <div><dt>Result</dt><dd>Every location checked, and your team's hours go to the ones that need a person.</dd></div>
      </dl>
      <p class="path__facts"><span>Starts with<b>a stack walkthrough</b></span><span>Replaces<b>nothing</b></span></p>
      <div class="path__cta"><a class="go" href="<?php echo esc_url(home_url('/solutions/over-100-locations/')); ?>">See the plan for over 100 locations</a></div>
    </article>
  </div>
</div></section>
