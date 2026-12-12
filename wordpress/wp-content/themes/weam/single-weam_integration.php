<?php
/**
 * FILE: wordpress/wp-content/themes/weam/single-weam_integration.php
 * DOES: One connector's page, /integrations/<slug>/. Only ever shown for a connector that is live and verified (inc/catalogue.php turns everything else into a 404).
 * HOLDS: Breadcrumb trail, title and summary, the facts an editor entered (what it syncs, setup time, the verified date, how it syncs from the catalogue), the free text,
 *       an optional screenshot (featured image), questions, the non-affiliation line and the two calls to action. Structured data is printed by the weam-core plugin.
 */
defined('ABSPATH') || exit;
get_header();
$cat = weam_catalogue();
?>
<?php while (have_posts()) : the_post();
    $id    = get_the_ID();
    $facts = Weam_CPT::integration_facts($id);
    $mode  = '';
    $label = '';
    foreach (($cat['items'] ?? []) as $item) {
        if (($item['slug'] ?? '') === get_post_field('post_name', $id)) {
            $mode = (string) ($item['sync_label'] ?? '');
            foreach ($cat['categories'] as $c) { if ($c['key'] === $item['category']) { $label = (string) $c['label']; } }
        }
    } ?>
<?php
$hf = [];
if ($mode) { $hf[] = ['How it syncs', $mode]; }
if ($facts['setup_time'] !== '') { $hf[] = ['Typical setup', $facts['setup_time']]; }
if ($facts['verified_on']) { $hf[] = ['Verified in production', wp_date('F j, Y', strtotime($facts['verified_on'] . ' 12:00:00 UTC'))]; }
get_template_part('template-parts/page-hero', null, ['crumbs' => [['Home', home_url('/')], ['Integrations', home_url('/integrations/')], [get_the_title(), '']], 'eyebrow' => $label,
    'h1' => get_the_title() . ' integration', 'lede' => has_excerpt() ? get_the_excerpt() : '', 'facts' => $hf, 'class' => 'int']); ?>
<section class="sec sec--white int"><div class="wrap">
  <?php if ($facts['syncs']) : ?>
    <h2>What it syncs</h2>
    <ul class="int__list"><?php foreach ($facts['syncs'] as $s) : ?><li><?php echo esc_html($s); ?></li><?php endforeach; ?></ul>
  <?php endif; ?>
  <?php if (has_post_thumbnail()) : ?><figure class="int__shot"><?php the_post_thumbnail('large'); ?></figure><?php endif; ?>
  <div class="int__body"><?php the_content(); ?></div>
  <?php if ($facts['faq']) : ?>
    <h2>Questions</h2>
    <div class="faq"><?php foreach ($facts['faq'] as [$q, $a]) : ?><details><summary><?php echo esc_html($q); ?></summary><p><?php echo esc_html($a); ?></p></details><?php endforeach; ?></div>
  <?php endif; ?>
  <p class="int__note"><?php echo esc_html(get_the_title()); ?> is a trademark of its owner. Weam is not affiliated with or endorsed by them.</p>
  <div class="int__ctas"><?php weam_ctas('integration'); ?></div>
</div></section>
<?php endwhile; get_footer();
