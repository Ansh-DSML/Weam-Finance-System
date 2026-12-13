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
<section class="sec sec--white int"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><ol>
    <li><a href="<?php echo esc_url(home_url('/')); ?>">Home</a></li>
    <li><a href="<?php echo esc_url(home_url('/integrations/')); ?>">Integrations</a></li>
    <li aria-current="page"><?php echo esc_html(get_the_title()); ?></li>
  </ol></nav>
  <?php if ($label) : ?><div class="sec__eyebrow"><?php echo esc_html($label); ?></div><?php endif; ?>
  <h1><?php echo esc_html(get_the_title()); ?> integration</h1>
  <?php if (has_excerpt()) : ?><p class="sec__lead"><?php echo esc_html(get_the_excerpt()); ?></p><?php endif; ?>
  <dl class="int__facts">
    <?php if ($mode) : ?><dt>How it syncs</dt><dd><?php echo esc_html($mode); ?></dd><?php endif; ?>
    <?php if ($facts['setup_time'] !== '') : ?><dt>Typical setup</dt><dd><?php echo esc_html($facts['setup_time']); ?></dd><?php endif; ?>
    <?php if ($facts['verified_on']) : ?><dt>Verified in production</dt><dd><time datetime="<?php echo esc_attr($facts['verified_on']); ?>"><?php echo esc_html(wp_date('F j, Y', strtotime($facts['verified_on'] . ' 12:00:00 UTC'))); ?></time></dd><?php endif; ?>
  </dl>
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
  <p class="int__note"><?php echo esc_html(get_the_title()); ?> is a trademark of its owner. weam|FinanceOS is not affiliated with or endorsed by them.</p>
  <div class="int__ctas"><?php weam_ctas('integration'); ?></div>
</div></section>
<?php endwhile; get_footer();
