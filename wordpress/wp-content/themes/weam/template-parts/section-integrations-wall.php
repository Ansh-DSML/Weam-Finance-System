<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-integrations-wall.php
 * DOES: Home section 5: the connector wall, filled from the integrations service and filterable by category.
 * HOLDS: Empty containers plus data attributes that assets/js/integrations.js fills.
 */
defined('ABSPATH') || exit; ?>
<section class="sec sec--white" id="integrations"><div class="wrap" data-weam-wall>
  <div class="sec__eyebrow">Integrations</div>
  <h2>Works with the tools you already pay for</h2>
  <div class="wall__pills" data-wall-pills></div>
  <div class="wall__grid" data-wall-grid>Loading connectors...</div>
</div></section>
