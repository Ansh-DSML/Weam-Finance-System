<?php
/**
 * FILE: wordpress/wp-content/themes/weam/single-weam_case_study.php
 * DOES: One customer story at /case-studies/<slug>/ (Task 9.1). Only reachable once the customer's written permission date is set (the plugin answers 404 otherwise).
 * HOLDS: Breadcrumb, customer name, headline result with its source, an approved quote (word for word), the story text and the two CTAs.
 */
defined('ABSPATH') || exit; get_header(); ?>
<?php while (have_posts()) : the_post(); $id = get_the_ID(); ?>
<?php $who = (string) get_post_meta($id, '_weam_customer', true); $res = (string) get_post_meta($id, '_weam_result', true);
get_template_part('template-parts/page-hero', null, ['crumbs' => [['Home', home_url('/')], ['Case studies', (string) get_post_type_archive_link('weam_case_study')], [get_the_title(), '']],
    'eyebrow' => $who, 'h1' => get_the_title(), 'lede' => $res]); ?>
<section class="sec sec--white"><div class="wrap narrow-col">
  <?php $q = (string) get_post_meta($id, '_weam_quote', true); if ($q !== '') : $by = (string) get_post_meta($id, '_weam_quote_by', true); ?>
  <blockquote class="cs__quote"><p><?php echo esc_html($q); ?></p><?php if ($by !== '') : ?><footer><?php echo esc_html($by); ?></footer><?php endif; ?></blockquote>
  <?php endif; ?>
  <div class="prose page-block"><?php the_content(); ?></div>
</div></section>
<?php get_template_part('template-parts/section-close', null, ['h2' => 'See what FinanceOS finds in your numbers', 'where' => 'case-study']); ?>
<?php endwhile; get_footer();
