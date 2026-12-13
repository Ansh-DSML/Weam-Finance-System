<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-integrations-wall.php
 * DOES: The /integrations/ page only (the home page no longer shows it): the connector wall, written into the page on the server so it works without JavaScript and search engines can read it.
 * HOLDS: An honest count line (how many are live, in beta, on request), category buttons (shown by integrations.js, which only hides and shows items), one card per connector with
 *       its label ("On request", "Beta", or its sync mode when live and verified), a link to the connector's page only when it is live and has one, and a plain message when the
 *       catalogue cannot be read. No browser request to the service is made.
 */
defined('ABSPATH') || exit;
$cat = weam_catalogue();
?>
<section class="sec sec--white" id="integrations"><div class="wrap" data-weam-wall>
  <div class="sec__head"><h2>Every connector and where it stands</h2></div>
<?php if ($cat === null) : ?>
  <p class="wall__empty">The connector list is not available right now. Tell us your stack on the call and we confirm what connects and when.</p>
<?php else : ?>
  <p class="sec__lead wall__count" data-wall-count><?php echo esc_html(weam_catalogue_line($cat['counts'])); ?></p>
  <div class="wall__pills" data-wall-pills hidden>
    <button type="button" aria-pressed="true" data-k="all">All (<?php echo (int) $cat['counts']['total']; ?>)</button>
    <?php foreach ($cat['categories'] as $c) : ?>
      <button type="button" aria-pressed="false" data-k="<?php echo esc_attr($c['key']); ?>"><?php echo esc_html($c['label']); ?> (<?php echo (int) $c['count']; ?>)</button>
    <?php endforeach; ?>
  </div>
  <p class="sr-only" role="status" aria-live="polite" data-wall-status></p>
  <ul class="wall__grid" data-wall-grid>
    <?php foreach ($cat['items'] as $item) :
        $logo = weam_logo_url('tools', (string) ($item['logo'] ?? $item['slug']));
        $page = weam_integration_page_url($item);
        $inner = ($logo ? '<img src="' . esc_url($logo) . '" alt="" loading="lazy" width="40" height="40">' : '')
               . '<b>' . esc_html($item['name']) . '</b><small>' . esc_html($item['sync_label']) . '</small>'; ?>
      <li class="wall__item wall__item--<?php echo esc_attr(str_replace('_', '-', (string) $item['status'])); ?>" data-category="<?php echo esc_attr($item['category']); ?>"><?php
        echo $page ? '<a class="wall__link" href="' . esc_url($page) . '">' . $inner . '</a>' : $inner;   // phpcs:ignore WordPress.Security.EscapeOutput -- every part is escaped above
      ?></li>
    <?php endforeach; ?>
  </ul>
<?php endif; ?>
</div></section>
