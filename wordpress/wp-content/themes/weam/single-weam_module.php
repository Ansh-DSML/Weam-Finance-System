<?php
/**
 * FILE: wordpress/wp-content/themes/weam/single-weam_module.php
 * DOES: One product page, /platform/<card>/ (the deep dive behind a command card), built only from the weam_module post: four blocks in a fixed order.
 * HOLDS: Block 1 the live royalty sandbox (cards that have one), the Ask Weam widget (the AI CFO card, only while Settings > Weam switches it on) or a labelled demo table, block 2 before and with Weam, block 3 the feature matrix with the 100-or-fewer /
 *       over-100 filter, block 4 the sticky bar with both calls to action; plus the breadcrumb, headline, summary, the example figure from the card and the editor's own text.
 *       A block whose content is empty is left out, so an unfinished card still renders as a clean page.
 */
defined('ABSPATH') || exit;
get_header();
while (have_posts()) : the_post();
    $post = get_post();
    $pp   = weam_product_page($post);
    $tier = ['small' => '100 locations or fewer', 'large' => 'Over 100 locations'];
    ?>
<section class="sec sec--white pp" data-weam-product="<?php echo esc_attr($post->post_name); ?>"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><ol>
    <li><a href="<?php echo esc_url(home_url('/')); ?>">Home</a></li>
    <li><a href="<?php echo esc_url(home_url('/platform/')); ?>">Platform</a></li>
    <li aria-current="page"><?php echo esc_html(get_the_title()); ?></li>
  </ol></nav>
  <?php if ($pp['mods'] !== '') : ?><div class="sec__eyebrow"><?php echo esc_html($pp['mods']); ?></div><?php endif; ?>
  <h1><?php echo esc_html(get_the_title()); ?></h1>
  <?php if ($pp['lede'] !== '') : ?><p class="sec__lead"><?php echo esc_html($pp['lede']); ?></p><?php endif; ?>
  <?php if ($pp['kpi'] !== '') : ?><p class="pp__kpi"><span class="card__kpi"><?php echo esc_html($pp['kpi']); ?></span> <span class="pp__kpi-note">Example from demo data, not a customer result.</span></p><?php endif; ?>
</div></section>

<?php if ($pp['sandbox'] === 'royalty') : ?>
<section class="sec sec--blush pp__block" id="sandbox" data-weam-sandbox aria-labelledby="sandbox-h"><div class="wrap">
  <div class="sec__eyebrow">Live sandbox</div>
  <h2 id="sandbox-h">Change a reported figure. See what Weam flags.</h2>
  <p class="sec__lead">Three units, three sources each. Edit what a franchisee reported and Weam works out the variance and the royalty shortfall, the same way it would on your data.</p>
  <div class="sandbox__rules">
    <div class="field"><label for="sb-royalty">Royalty rate (%)</label><input id="sb-royalty" name="royalty_pct" type="number" inputmode="decimal" min="0" max="100" step="0.5" value="6"></div>
    <div class="field"><label for="sb-tol">Tolerance (%)</label><input id="sb-tol" name="tolerance_pct" type="number" inputmode="decimal" min="0" max="20" step="0.1" value="1"></div>
    <button type="button" class="sandbox__reset" data-sb-reset>Reset the example</button>
  </div>
  <div class="sandbox__scroll" tabindex="0" role="region" aria-label="Reconciliation results"><table class="sandbox__table" data-sb-table><caption class="sr-only">Reported, system and deposit figures per unit, with the variance Weam finds</caption><tbody><tr><td>Loading the example...</td></tr></tbody></table></div>
  <p class="sandbox__summary" role="status" aria-live="polite" data-sb-summary></p>
  <details class="sandbox__csv">
    <summary>Try a spreadsheet of your own (demo only)</summary>
    <p class="sandbox__warn"><strong>Do not upload real data.</strong> This demo reads the file in your browser, sends the figures to be matched, and keeps nothing. Columns: unit, reported, system, deposits (period is optional). Up to 500 rows and 200 KB.</p>
    <label class="sandbox__drop" data-sb-drop>Drop a .csv file here or choose one<input type="file" accept=".csv,text/csv" data-sb-file></label>
  </details>
  <p class="sandbox__note" data-legal="examples">Demo data and demo rules, not customer results. Nothing you type or upload is stored.</p>
  <noscript><p class="sandbox__warn">The sandbox needs JavaScript. The example: Unit 042 reported $118,400, the system and the bank both show $124,950, so the variance is $6,550 (5.24%) and, at a 6% royalty, the shortfall is $393.00.</p></noscript>
</div></section>
<?php elseif ($pp['widget'] === 'assistant' && weam_assistant_on()) : get_template_part('template-parts/section-assistant'); ?>
<?php elseif ($pp['demo']['columns']) : ?>
<section class="sec sec--blush pp__block" id="demo" aria-labelledby="demo-h"><div class="wrap">
  <div class="sec__eyebrow">What it looks like</div>
  <h2 id="demo-h"><?php echo esc_html($pp['demo_title'] !== '' ? $pp['demo_title'] : 'An example'); ?></h2>
  <div class="sandbox__scroll" tabindex="0" role="region" aria-label="<?php echo esc_attr($pp['demo_title'] !== '' ? $pp['demo_title'] : 'Example'); ?>">
    <table class="demo">
      <?php if ($pp['demo_title'] !== '') : ?><caption class="sr-only"><?php echo esc_html($pp['demo_title']); ?></caption><?php endif; ?>
      <thead><tr><?php foreach ($pp['demo']['columns'] as $col) : ?><th scope="col"><?php echo esc_html($col); ?></th><?php endforeach; ?></tr></thead>
      <tbody><?php foreach ($pp['demo']['rows'] as $row) : ?><tr><?php foreach ($row as $n => $cell) : ?><?php echo $n === 0 ? '<th scope="row">' : '<td>'; echo weam_demo_cell($cell, $pp['demo']['columns'][$n]); echo $n === 0 ? '</th>' : '</td>'; // phpcs:ignore WordPress.Security.EscapeOutput -- weam_demo_cell() escapes ?><?php endforeach; ?></tr><?php endforeach; ?></tbody>
    </table>
  </div>
  <?php if ($pp['demo_note'] !== '') : ?><p class="sandbox__note" data-legal="examples"><?php echo esc_html($pp['demo_note']); ?></p><?php endif; ?>
</div></section>
<?php endif; ?>

<?php if ($pp['before_after']) : ?>
<section class="sec sec--white pp__block" id="compare" aria-labelledby="compare-h"><div class="wrap">
  <div class="sec__eyebrow">Before and with Weam</div>
  <h2 id="compare-h">What changes on Monday morning</h2>
  <div class="ba">
    <div class="ba__col ba__col--before"><h3>Before</h3><ul><?php foreach ($pp['before_after'] as [$b, $a]) : ?><li><?php echo esc_html($b); ?></li><?php endforeach; ?></ul></div>
    <div class="ba__col ba__col--after"><h3>With Weam</h3><ul><?php foreach ($pp['before_after'] as [$b, $a]) : ?><li><?php echo esc_html($a); ?></li><?php endforeach; ?></ul></div>
  </div>
</div></section>
<?php endif; ?>

<?php if ($pp['matrix']) : ?>
<section class="sec sec--butter pp__block" id="matrix" data-weam-matrix aria-labelledby="matrix-h"><div class="wrap">
  <div class="sec__eyebrow">What is included</div>
  <h2 id="matrix-h">Pick your size</h2>
  <div class="switch" role="group" aria-label="Show capabilities for" data-matrix-switch hidden>
    <button type="button" aria-pressed="true" data-tier="all">All</button>
    <button type="button" aria-pressed="false" data-tier="small"><?php echo esc_html($tier['small']); ?></button>
    <button type="button" aria-pressed="false" data-tier="large"><?php echo esc_html($tier['large']); ?></button>
  </div>
  <p class="sr-only" role="status" aria-live="polite" data-matrix-status></p>
  <div class="sandbox__scroll" tabindex="0" role="region" aria-label="Capabilities by size">
    <table class="matrix">
      <caption class="sr-only">Capabilities and which size of brand they are part of</caption>
      <thead><tr><th scope="col">Capability</th><th scope="col"><?php echo esc_html($tier['small']); ?></th><th scope="col"><?php echo esc_html($tier['large']); ?></th></tr></thead>
      <tbody><?php foreach ($pp['matrix'] as [$feature, $t]) : ?>
        <tr data-tier="<?php echo esc_attr($t); ?>"><th scope="row"><?php echo esc_html($feature); ?></th>
          <td><?php echo $t === 'large' ? 'Not part of this path' : 'Included'; ?></td>
          <td><?php echo $t === 'small' ? 'Not part of this path' : 'Included'; ?></td></tr>
      <?php endforeach; ?></tbody>
    </table>
  </div>
  <p class="sec__note">Up to 100 locations Weam can be the full finance system. Above 100 it sits on top of the systems you already run.</p>
</div></section>
<?php endif; ?>

<?php if (trim((string) $post->post_content) !== '') : ?>
<section class="sec sec--white pp__block"><div class="wrap"><div class="pp__body"><?php the_content(); ?></div></div></section>
<?php endif; ?>
<?php endwhile; ?>
<div class="pbar" data-product-bar><div class="wrap pbar__in"><?php weam_ctas('product-bar', 'btn--sm'); ?></div></div>
<?php get_footer();
