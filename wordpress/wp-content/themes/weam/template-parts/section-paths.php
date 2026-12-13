<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-paths.php
 * DOES: Prints the two plan cards: up to 100 locations, and over 100 locations. Used right under the hero.
 * HOLDS: Two separate cards (never tabs, never a table), each with one link to its own plan page. tiers.js marks the card that fits the visitor's size.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--paper" id="scale"><div class="wrap">
  <div class="sec__head" data-lag>
    <h2>Pick your size. See your plan.</h2>
    <p class="sec__lead">Two plans for two kinds of network. Each stands on its own, so you only read the one that is yours.</p>
  </div>
  <div class="paths">
    <article class="path" id="path-small" data-path="small" data-tilt>
      <span class="path__tag">Up to 100 locations</span>
      <h3>We run your whole finance system</h3>
      <p class="path__lead">Leave the spreadsheets behind. One ledger with the royalty, fund and risk checks already built in.</p>
      <ul class="path__list">
        <li>General ledger, payables and invoicing, with everything QuickBooks does</li>
        <li>Royalty, brand fund and fee engine in the same books</li>
        <li>Move over at your pace, or start on top of your tools first</li>
      </ul>
      <p class="path__facts"><span>Starts with<b>a pilot</b></span><span>Needs<b>3 to 5 locations</b></span></p>
      <div class="path__cta"><a class="go" href="<?php echo esc_url(home_url('/solutions/up-to-100-locations/')); ?>">See the plan for up to 100 locations</a></div>
    </article>
    <article class="path" id="path-large" data-path="large" data-tilt>
      <span class="path__tag">Over 100 locations</span>
      <h3>We sit on top of what you run</h3>
      <p class="path__lead">Keep your ERP, CRM and field-service tools. We connect them, reconcile every location and flag what they miss.</p>
      <ul class="path__list">
        <li>Read-only connections and no migration</li>
        <li>Every location matched to its bank deposits</li>
        <li>Each exception routed to a named owner</li>
      </ul>
      <p class="path__facts"><span>Starts with<b>a stack walkthrough</b></span><span>Replaces<b>nothing</b></span></p>
      <div class="path__cta"><a class="go" href="<?php echo esc_url(home_url('/solutions/over-100-locations/')); ?>">See the plan for over 100 locations</a></div>
    </article>
  </div>
</div></section>
