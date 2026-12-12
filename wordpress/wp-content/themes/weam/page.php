<?php
/**
 * FILE: wordpress/wp-content/themes/weam/page.php
 * DOES: Default template for standard pages: Security and audit, About and contact, Privacy and Terms (Task 9.1).
 * HOLDS: Breadcrumb, headline and intro from weam_page_data(), then the editor's content if the page has any, otherwise the default text blocks;
 *       the contact block (About only, from Settings), a "last updated" line on legal pages and, where the page asks for it, the two CTAs.
 */
defined('ABSPATH') || exit; get_header(); ?>
<?php while (have_posts()) : the_post();
    $slug = (string) get_post_field('post_name');
    $d = weam_page_data($slug);
    $own = trim(wp_strip_all_tags((string) get_the_content())) !== '';
    $contact = weam_contact(); ?>
<?php get_template_part('template-parts/page-hero', null, [
    'crumbs' => [['Home', home_url('/')], [get_the_title(), '']], 'eyebrow' => (string) ($d['eyebrow'] ?? ''), 'h1' => (string) ($d['h1'] ?? get_the_title()),
    'lede' => (string) ($d['lede'] ?? ''), 'answer' => (string) ($d['answer'] ?? ''),
]); ?>
<section class="sec sec--white"><div class="wrap pagebody">
  <div class="prose">
    <?php if ($own) { the_content(); } else { weam_render_blocks($d['blocks'] ?? []); } ?>
    <?php if ($slug === 'about' || $slug === 'security') :
        $has_contact = $contact['email'] !== '' || ($slug === 'about' && $contact['address'] !== ''); ?>
      <?php if ($has_contact) : ?>
      <h2 id="contact"><?php echo $slug === 'about' ? 'Contact' : 'Report a security problem'; ?></h2>
      <?php if ($contact['email'] !== '') : ?><p><a href="mailto:<?php echo esc_attr($contact['email']); ?>"><?php echo esc_html($contact['email']); ?></a></p><?php endif; ?>
      <?php if ($slug === 'about' && $contact['address'] !== '') : ?><p class="prose__address"><?php echo nl2br(esc_html($contact['address'])); ?></p><?php endif; ?>
      <?php endif; ?>
    <?php endif; ?>
    <?php if (!empty($d['updated'])) : ?><p class="prose__updated">Last updated <time datetime="<?php echo esc_attr($d['updated']); ?>"><?php echo esc_html(date_i18n('j F Y', strtotime($d['updated'] . ' 12:00 UTC'))); ?></time></p><?php endif; ?>
  </div>
  <aside class="rail" aria-label="Related pages">
    <p class="rail__title">Related</p>
    <ul>
      <?php foreach ([['about', 'About and contact'], ['security', 'Security and audit'], ['privacy', 'Privacy notice'], ['terms', 'Terms of use']] as [$rs, $rl]) : if ($rs === $slug) { continue; } ?>
      <li><a href="<?php echo esc_url(home_url('/' . $rs . '/')); ?>"><?php echo esc_html($rl); ?></a></li>
      <?php endforeach; ?>
    </ul>
    <p class="rail__note">FinanceOS is built by Weam (weam.ai).</p>
    <p class="rail__cta"><?php weam_cta('book', 'rail-' . $slug); ?></p>
  </aside>
</div></section>
<?php endwhile; get_footer();
