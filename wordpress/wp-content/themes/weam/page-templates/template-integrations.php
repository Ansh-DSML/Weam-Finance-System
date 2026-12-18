<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page-templates/template-integrations.php
 * DOES: Page template for /integrations/: the connectors grouped by kind of tool, with the full list folded away below and category buttons that filter it.
 * HOLDS: Breadcrumb, the one h1 and an intro (weam_page_data), jump links to each kind of tool, the wall container used by integrations.js, and a closing CTA pair.
 */
/* Template Name: Integrations */
defined('ABSPATH') || exit;
$d = weam_page_data('integrations');
$kinds = weam_catalogue()['categories'] ?? [];
get_header(); ?>
<section class="sec sec--white sec--flush"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><ol>
    <li><a href="<?php echo esc_url(home_url('/')); ?>">Home</a></li>
    <li><span aria-current="page">Integrations</span></li>
  </ol></nav>
  <h1 class="page-title"><?php echo esc_html($d['h1']); ?></h1>
  <p class="sec__lead"><?php echo esc_html($d['lede']); ?></p>
  <?php if (!empty($d['answer'])) : ?><p class="answer"><?php echo esc_html($d['answer']); ?></p><?php endif; ?>
  <?php if ($kinds) : ?>
  <nav class="jump" aria-label="Jump to a kind of tool">
    <?php foreach ($kinds as $k) : ?><a href="#cat-<?php echo esc_attr(str_replace('_', '-', (string) $k['key'])); ?>"><?php echo esc_html($k['label']); ?></a><?php endforeach; ?>
  </nav>
  <?php endif; ?>
</div></section>
<?php get_template_part('template-parts/section-integrations-wall'); ?>
<section class="sec sec--yellow"><div class="wrap"><h2>Do not see your tool?</h2><p class="ctas ctas--start"><?php weam_ctas('integrations'); ?></p></div></section>
<?php get_footer();
