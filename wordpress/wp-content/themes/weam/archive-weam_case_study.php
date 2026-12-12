<?php
/**
 * FILE: wordpress/wp-content/themes/weam/archive-weam_case_study.php
 * DOES: The case study list at /case-studies/ (Task 9.1).
 * HOLDS: Only stories whose customer has given written permission (the plugin filters the query). With none, an honest empty state that names no
 *       customer and shows no number, and tells search engines not to list the page (Weam_SEO::robots()).
 */
defined('ABSPATH') || exit;
$d = weam_page_data('case-studies');
get_header(); ?>
<section class="sec sec--white"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><ol>
    <li><a href="<?php echo esc_url(home_url('/')); ?>">Home</a></li>
    <li><span aria-current="page">Case studies</span></li>
  </ol></nav>
  <h1 class="page-title"><?php echo esc_html($d['h1']); ?></h1>
  <p class="sec__lead"><?php echo esc_html($d['lede']); ?></p>
  <?php if (have_posts()) : ?>
  <div class="cs-list">
    <?php while (have_posts()) : the_post(); $id = get_the_ID(); ?>
    <article class="cs">
      <?php $who = (string) get_post_meta($id, '_weam_customer', true); if ($who !== '') : ?><div class="cs__who"><?php echo esc_html($who); ?></div><?php endif; ?>
      <h2><?php echo esc_html(get_the_title()); ?></h2>
      <?php $res = (string) get_post_meta($id, '_weam_result', true); if ($res !== '') : ?><p class="cs__result"><?php echo esc_html($res); ?></p><?php endif; ?>
      <a href="<?php the_permalink(); ?>">Read the story<span class="sr-only">: <?php echo esc_html(get_the_title()); ?></span></a>
    </article>
    <?php endwhile; ?>
  </div>
  <?php else : ?>
  <div class="empty">
    <h2>No stories yet</h2>
    <p>We publish a customer story only when the customer has agreed in writing to the story, their name and the numbers. We have none to show yet, and we will not publish an anonymous or invented one.</p>
    <p>Until then, you can try the demos on the <a href="<?php echo esc_url(home_url('/platform/')); ?>">platform page</a>, or ask for a pilot on your own locations and see your own numbers.</p>
    <p class="ctas ctas--start"><?php weam_ctas('case-studies'); ?></p>
  </div>
  <?php endif; ?>
</div></section>
<?php get_footer();
