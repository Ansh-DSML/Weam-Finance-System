<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-two-tiers.php
 * DOES: Home section 3: the 100-or-fewer versus over-100 switcher that lets visitors self-segment.
 * HOLDS: Two tabs and two panels (full finance system vs intelligence layer on top). Small inline script toggles them.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--white" id="scale"><div class="wrap">
  <div class="sec__eyebrow">Two ways in</div>
  <h2>Keep your systems, or replace the spreadsheets</h2>
  <div class="switch" role="tablist" aria-label="Brand size">
    <button role="tab" id="tab-small" aria-selected="true" aria-controls="tier-small" type="button">100 locations or fewer</button>
    <button role="tab" id="tab-large" aria-selected="false" aria-controls="tier-large" type="button">Over 100 locations</button>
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
<script>
(function(){var a=document.getElementById('tab-small'),b=document.getElementById('tab-large'),s=document.getElementById('tier-small'),l=document.getElementById('tier-large');
function show(small){a.setAttribute('aria-selected',small);b.setAttribute('aria-selected',!small);s.hidden=!small;l.hidden=small;}
a.onclick=function(){show(true)};b.onclick=function(){show(false)};})();
</script>
