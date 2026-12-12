<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/page-hero.php
 * DOES: The opening band of every inner page: breadcrumb, eyebrow, serif title, intro, then either a side panel of facts or a drawn ledger motif.
 * HOLDS: Args: crumbs (list of [label, url or '']), eyebrow, h1, lede, answer, kpi, aside (['title' => string, 'items' => list of [label, note, url or '']]),
 *       facts (list of [term, value]), attrs (extra attributes for the section, already escaped), class (extra class). Markup only; the look is in sections.css (.ph).
 */
defined('ABSPATH') || exit;
$a = wp_parse_args($args ?? [], ['crumbs' => [], 'eyebrow' => '', 'h1' => '', 'lede' => '', 'answer' => '', 'kpi' => '', 'aside' => null, 'facts' => [], 'attrs' => '', 'class' => '']);
$has_side = !empty($a['aside']['items']) || !empty($a['facts']);
?>
<section class="ph <?php echo esc_attr($a['class']); ?>"<?php echo $a['attrs'] ? ' ' . $a['attrs'] : ''; ?>>
  <div class="wrap ph__grid<?php echo $has_side ? '' : ' ph__grid--motif'; ?>">
    <div class="ph__main">
      <?php if ($a['crumbs']) : ?>
      <nav class="crumbs" aria-label="Breadcrumb"><ol>
        <?php foreach ($a['crumbs'] as [$label, $url]) : ?>
          <?php if ($url) : ?><li><a href="<?php echo esc_url($url); ?>"><?php echo esc_html($label); ?></a></li>
          <?php else : ?><li aria-current="page"><?php echo esc_html($label); ?></li><?php endif; ?>
        <?php endforeach; ?>
      </ol></nav>
      <?php endif; ?>
      <?php if ($a['eyebrow'] !== '') : ?><div class="sec__eyebrow"><?php echo esc_html($a['eyebrow']); ?></div><?php endif; ?>
      <h1 class="page-title"><?php echo esc_html($a['h1']); ?></h1>
      <?php if ($a['lede'] !== '') : ?><p class="ph__lede"><?php echo esc_html($a['lede']); ?></p><?php endif; ?>
      <?php if ($a['answer'] !== '') : $sent = weam_sentences($a['answer']); ?>
      <?php if (count($sent) >= 3) : ?><div class="ph__short"><p class="ph__short-t">In short</p><ul class="ticks ticks--col"><?php foreach ($sent as $b) : ?><li><?php echo esc_html($b); ?></li><?php endforeach; ?></ul></div>
      <?php else : ?><p class="ph__answer answer"><?php echo esc_html($a['answer']); ?></p><?php endif; ?>
      <?php endif; ?>
      <?php if ($a['kpi'] !== '') : ?><p class="pp__kpi"><span class="card__kpi"><?php echo esc_html($a['kpi']); ?></span> <span class="pp__kpi-note">Example from demo data, not a customer result.</span></p><?php endif; ?>
    </div>
    <?php if (!empty($a['aside']['items'])) : ?>
    <aside class="ph__aside" aria-label="<?php echo esc_attr($a['aside']['title']); ?>">
      <p class="ph__aside-title"><?php echo esc_html($a['aside']['title']); ?></p>
      <ol class="ph__list">
        <?php foreach ($a['aside']['items'] as [$label, $note, $url]) : ?>
        <li><?php if ($url) : ?><a href="<?php echo esc_url($url); ?>"><?php endif; ?><b><?php echo esc_html($label); ?></b><?php if ($note !== '') : ?><span><?php echo esc_html($note); ?></span><?php endif; ?><?php if ($url) : ?></a><?php endif; ?></li>
        <?php endforeach; ?>
      </ol>
    </aside>
    <?php elseif (!empty($a['facts'])) : ?>
    <aside class="ph__aside" aria-label="At a glance">
      <p class="ph__aside-title">At a glance</p>
      <dl class="ph__facts"><?php foreach ($a['facts'] as [$t, $v]) : ?><div><dt><?php echo esc_html($t); ?></dt><dd><?php echo esc_html($v); ?></dd></div><?php endforeach; ?></dl>
    </aside>
    <?php else : ?>
    <svg class="ph__motif" viewBox="0 0 420 300" aria-hidden="true" focusable="false">
      <line x1="10" y1="270" x2="410" y2="270"/>
      <path d="M40 270V190H88V270M120 270V150H168V270M200 270V170H248V270M280 270V110H328V270M360 270V132H408V270"/>
      <path class="hl" d="M24 210L144 138L224 158L304 84L396 106"/>
      <circle class="dot" cx="304" cy="84" r="6"/>
    </svg>
    <?php endif; ?>
  </div>
</section>
