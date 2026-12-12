<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/stats.php
 * DOES: A strip of counted numbers for the tier: modules, features, alerts, KPIs, reports, and the Native / Overlay split as a bar.
 * HOLDS: Numbers come from the catalogue data, never typed here. tier.js counts them up once when the strip scrolls into view; the final figure is already in the HTML.
 */
defined('ABSPATH') || exit;
$tier = $args['tier']; $t = $args['data']; $cap = weam_cap();
$alerts = array_sum(array_map(fn($g) => count($g['items']), $cap['alerts'] ?? []));
$kpis = array_sum(array_map(fn($g) => count($g['items']), $cap['kpis'] ?? []));
$reports = count($cap['reports'] ?? []);
$tot = max(1, $t['total']);
$stats = [[(string) $t['modules_n'], 'modules'], [(string) $t['total'], 'features'], [(string) $alerts, 'alert types'], [(string) $kpis, 'KPIs'], [(string) $reports, 'reports and packs']];
?>
<section class="sec sec--blush tier-stats" id="numbers" aria-label="The tier in numbers"><div class="wrap">
  <ul class="bignums">
    <?php foreach ($stats as [$n, $l]) : ?><li data-rise><b data-count="<?php echo esc_attr($n); ?>"><?php echo esc_html($n); ?></b><span><?php echo esc_html($l); ?></span></li><?php endforeach; ?>
  </ul>
  <div class="split-bar" data-rise>
    <p class="split-bar__title">How the <?php echo (int) $t['total']; ?> features are delivered in this tier</p>
    <div class="split-bar__bar" role="img" aria-label="<?php echo esc_attr($t['native'] . ' native, ' . $t['both'] . ' native plus overlay, ' . $t['overlay'] . ' overlay'); ?>">
      <?php foreach ([['native', $t['native'], 'Native'], ['both', $t['both'], 'Native + Overlay'], ['overlay', $t['overlay'], 'Overlay']] as [$k, $n, $l]) : if (!$n) { continue; } ?>
        <span class="seg seg--<?php echo $k; ?>" style="--w:<?php echo round($n / $tot * 100, 2); ?>%"><i><?php echo (int) $n; ?></i></span>
      <?php endforeach; ?>
    </div>
    <ul class="split-bar__key"><?php foreach ([['native', $t['native'], 'Native'], ['both', $t['both'], 'Native + Overlay'], ['overlay', $t['overlay'], 'Overlay']] as [$k, $n, $l]) : if (!$n) { continue; } ?><li><span class="dot dot--<?php echo $k; ?>"></span><?php echo esc_html($l); ?> <b><?php echo (int) $n; ?></b></li><?php endforeach; ?></ul>
  </div>
</div></section>
