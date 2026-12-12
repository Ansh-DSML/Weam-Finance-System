<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/tier/chart.php
 * DOES: "Where the capability is": one horizontal bar per module, sized by the number of features, split into Native / Native + Overlay / Overlay, grouped by area. Each bar links to its module in the explorer.
 * HOLDS: Pure HTML and CSS bars (no chart library). The bars grow when the section scrolls into view; without script they are already full.
 */
defined('ABSPATH') || exit;
$tier = $args['tier']; $t = $args['data'];
$max = max(1, ...array_map(fn($m) => count($m['features']), $t['modules']));
$groups = [];
foreach ($t['modules'] as $m) { $groups[$m['group']][] = $m; }
?>
<section class="sec sec--white tier-chart" id="chart"><div class="wrap">
  <div class="sec__head"><div><div class="sec__eyebrow">Where the capability is</div><h2>Every module, sized by what is inside.</h2></div>
    <p>Each bar is one module. Select a bar to jump to its features.</p></div>
  <div class="barchart" data-barchart>
    <?php foreach ($groups as $g => $mods) : ?>
    <div class="barchart__group"><p class="barchart__g"><?php echo esc_html($g); ?></p>
      <?php foreach ($mods as $m) :
        $n = count($m['features']); $c = ['Native' => 0, 'Native + Overlay' => 0, 'Overlay' => 0];
        foreach ($m['features'] as $f) { $c[$f['delivery']] = ($c[$f['delivery']] ?? 0) + 1; } ?>
      <a class="barrow" href="#<?php echo esc_attr($m['slug']); ?>" data-open="<?php echo esc_attr($m['slug']); ?>">
        <span class="barrow__l"><i><?php echo str_pad((string) $m['n'], 2, '0', STR_PAD_LEFT); ?></i><?php echo esc_html($m['short']); ?></span>
        <span class="barrow__b" style="--w:<?php echo round($n / $max * 100, 2); ?>%"><span class="bar">
          <?php foreach ([['native', 'Native'], ['both', 'Native + Overlay'], ['overlay', 'Overlay']] as [$k, $lab]) : $v = $c[$lab] ?? 0; if (!$v) { continue; } ?><span class="seg seg--<?php echo $k; ?>" style="flex:<?php echo $v; ?>"></span><?php endforeach; ?>
        </span></span>
        <span class="barrow__n"><?php echo $n; ?></span>
      </a>
      <?php endforeach; ?>
    </div>
    <?php endforeach; ?>
  </div>
  <ul class="split-bar__key barchart__key"><li><span class="dot dot--native"></span>Native</li><li><span class="dot dot--both"></span>Native + Overlay</li><li><span class="dot dot--overlay"></span>Overlay</li></ul>
</div></section>
