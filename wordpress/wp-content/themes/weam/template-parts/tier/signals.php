<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/signals.php
 * DOES: "What gets flagged, measured and produced": three tabs (alert types, KPIs, reports and packs) over the catalogue's appendices, each as grouped bullet cards.
 * HOLDS: Tabs are buttons with aria-selected and role=tab (tier.js switches the panels; without script all three panels are shown one after another). Every alert becomes an owned, tracked exception.
 */
defined('ABSPATH') || exit;
$cap = weam_cap();
$na = array_sum(array_map(fn($g) => count($g['items']), $cap['alerts']));
$nk = array_sum(array_map(fn($g) => count($g['items']), $cap['kpis']));
$nr = count($cap['reports']);
?>
<section class="sec sec--blush tier-signals" id="signals" data-tabs><div class="wrap">
  <div class="sec__head"><div><div class="sec__eyebrow">Alerts, KPIs and reports</div><h2>What gets flagged, measured and produced.</h2></div>
    <p>Every alert creates an owned, tracked exception. Thresholds are set per brand.</p></div>
  <div class="tabs" role="tablist" aria-label="Alerts, KPIs and reports">
    <button role="tab" id="tab-alerts" aria-controls="panel-alerts" aria-selected="true" type="button" data-tab="alerts">Alerts <b><?php echo $na; ?></b></button>
    <button role="tab" id="tab-kpis" aria-controls="panel-kpis" aria-selected="false" tabindex="-1" type="button" data-tab="kpis">KPI library <b><?php echo $nk; ?></b></button>
    <button role="tab" id="tab-reports" aria-controls="panel-reports" aria-selected="false" tabindex="-1" type="button" data-tab="reports">Reports and packs <b><?php echo $nr; ?></b></button>
  </div>
  <div class="tabpanel" role="tabpanel" id="panel-alerts" aria-labelledby="tab-alerts" data-panel="alerts">
    <div class="bcards"><?php foreach ($cap['alerts'] as $g) : ?>
      <article class="bcard bcard--alert"><h3><?php echo esc_html($g['group']); ?> <small><?php echo count($g['items']); ?></small></h3><ul><?php foreach ($g['items'] as $it) : ?><li><?php echo esc_html($it); ?></li><?php endforeach; ?></ul></article>
    <?php endforeach; ?></div>
  </div>
  <div class="tabpanel" role="tabpanel" id="panel-kpis" aria-labelledby="tab-kpis" data-panel="kpis">
    <div class="bcards"><?php foreach ($cap['kpis'] as $g) : ?>
      <article class="bcard"><h3><?php echo esc_html($g['group']); ?> <small><?php echo count($g['items']); ?></small></h3><ul><?php foreach ($g['items'] as $it) : ?><li><?php echo esc_html($it); ?></li><?php endforeach; ?></ul></article>
    <?php endforeach; ?></div>
  </div>
  <div class="tabpanel" role="tabpanel" id="panel-reports" aria-labelledby="tab-reports" data-panel="reports">
    <ol class="reports"><?php foreach ($cap['reports'] as $i => $r) : ?><li><i><?php echo str_pad((string) ($i + 1), 2, '0', STR_PAD_LEFT); ?></i><?php echo esc_html($r); ?></li><?php endforeach; ?></ol>
  </div>
</div></section>
