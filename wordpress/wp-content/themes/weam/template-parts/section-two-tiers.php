<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-two-tiers.php
 * DOES: Home section 3: the 100-or-fewer versus over-100 switcher that lets visitors self-segment.
 * HOLDS: Two tabs and two panels (full finance system vs intelligence layer on top). Behaviour lives in assets/js/tiers.js (arrow keys, ?size=,
 *       calculator hint); there is no inline script, so a strict Content-Security-Policy can be used.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--white" id="scale"><div class="wrap">
  <div class="sec__eyebrow">Two ways in</div>
  <h2>Keep your systems, or replace the spreadsheets</h2>
  <?php if (!is_page('solutions')) : ?><p class="more"><a href="<?php echo esc_url(home_url('/solutions/')); ?>">Compare the two side by side</a></p><?php endif; ?>
  <div class="switch" role="tablist" aria-label="Brand size">
    <button role="tab" id="tab-small" data-tier="small" aria-selected="true" aria-controls="tier-small" tabindex="0" type="button">100 locations or fewer</button>
    <button role="tab" id="tab-large" data-tier="large" aria-selected="false" aria-controls="tier-large" tabindex="-1" type="button">Over 100 locations</button>
  </div>
  <div class="tier" id="tier-small" role="tabpanel" aria-labelledby="tab-small">
    <div class="panel"><h3>Your full finance system</h3><p>Ledger, payables, invoicing, payroll-to-ledger and the royalty engine in one place, with everything QuickBooks does.</p>
      <ul><li>General ledger and multi-entity books</li><li>Bills, approvals and payment runs</li><li>Royalty and ad-fund engine built in</li></ul></div>
    <div class="panel"><h3>Start with</h3><p>A pilot on three to five locations, then move the books over at your pace.</p><?php weam_cta('pilot', 'tier-small'); ?></div>
  </div>
  <div class="tier" id="tier-large" role="tabpanel" aria-labelledby="tab-large" hidden>
    <div class="panel"><h3>An intelligence layer on top</h3><p>Your ERP, field-service and CRM tools stay untouched. Weam consolidates, reconciles and flags exceptions above them.</p>
      <ul><li>No migration</li><li>Read-only connections</li><li>Exceptions routed to owners</li></ul></div>
    <div class="panel"><h3>Start with</h3><p>A walkthrough of how it connects to your stack and your franchise agreement.</p><?php weam_cta('book', 'tier-large'); ?></div>
  </div>
</div></section>
