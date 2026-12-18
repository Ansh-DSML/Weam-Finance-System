<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/section-integrations-wall.php
 * DOES: The /integrations/ page only: the connectors grouped by kind of tool, written into the page on the server so it works without JavaScript and search engines can read it. Each kind of tool has one sentence about what
 *       we do with it and two cards (logo or letters, name, the catalogue's own status, a short description, three plain lines); the other connectors of that kind are counted, and the full list sits folded away below.
 * HOLDS: An honest count line (how many are live, in beta, on request), one block per category from the catalogue, two cards each from inc/integration-cards.php (name, logo and status always from the catalogue; a link to
 *       the connector's page only when it is live and has one), a "see the rest" button for each block (shown by integrations.js), and the folded full list: category buttons (shown by integrations.js, which only
 *       hides and shows items), one tile per connector with its label ("On request", "Beta", or its sync mode when live and verified), and a plain message when the catalogue cannot be read. No browser request to the
 *       service is made. No second section is nested inside, so the page's wall is one block from its opening tag to its closing tag.
 */
defined('ABSPATH') || exit;
$cat   = weam_catalogue();
$copy  = weam_integration_cards();
$by    = [];
foreach ($cat['items'] ?? [] as $it) { $by[(string) ($it['slug'] ?? '')] = $it; }
?>
<section class="sec sec--white" id="integrations"><div class="wrap" data-weam-wall>
  <div class="sec__head"><h2>What we connect to, by kind of tool</h2></div>
<?php if ($cat === null) : ?>
  <p class="wall__empty">The connector list is not available right now. Tell us your stack on the call and we confirm what connects and when.</p>
<?php else : ?>
  <p class="sec__lead wall__count" data-wall-count><?php echo esc_html(weam_catalogue_line($cat['counts'])); ?></p>
  <?php foreach ($cat['categories'] as $c) :
      $key   = (string) $c['key'];
      $block = $copy[$key] ?? null;
      $cards = [];
      foreach ($block['cards'] ?? [] as $slug => [$desc, $lines]) {
          if (isset($by[$slug]) && ($by[$slug]['category'] ?? '') === $key) { $cards[] = [$by[$slug], $desc, $lines]; }
      }
      $more = max(0, (int) $c['count'] - count($cards)); ?>
  <div class="cat" id="cat-<?php echo esc_attr(str_replace('_', '-', $key)); ?>">
    <div class="cat__head"><h3 class="cat__h"><?php echo esc_html($c['label']); ?></h3><span class="cat__n"><?php echo (int) $c['count']; ?> <?php echo (int) $c['count'] === 1 ? 'connector' : 'connectors'; ?></span></div>
    <?php if ($block) : ?><p class="cat__lead"><?php echo esc_html($block['lead']); ?></p><?php endif; ?>
    <?php if ($cards) : ?>
    <ul class="cat__cards">
      <?php foreach ($cards as $n => [$item, $desc, $lines]) :
          $logo = weam_logo_url('tools', (string) ($item['logo'] ?? $item['slug']));
          $page = weam_integration_page_url($item);
          $name = '<h4 class="icard__name">' . esc_html($item['name']) . '</h4>'; ?>
      <li class="icard">
        <div class="icard__top">
          <span class="icard__logo"><?php echo $logo ? '<img src="' . esc_url($logo) . '" alt="" loading="lazy" width="36" height="36">' : '<span class="icard__mono">' . esc_html(weam_integration_monogram((string) $item['name'])) . '</span>'; // phpcs:ignore WordPress.Security.EscapeOutput -- every part is escaped ?></span>
          <?php echo $page ? '<a class="icard__link" href="' . esc_url($page) . '">' . $name . '</a>' : $name; // phpcs:ignore WordPress.Security.EscapeOutput -- every part is escaped ?>
          <span class="icard__badge icard__badge--<?php echo esc_attr(str_replace('_', '-', (string) $item['status'])); ?>"><?php echo esc_html($item['sync_label']); ?></span>
        </div>
        <p class="icard__desc"><?php echo esc_html($desc); ?></p>
        <ul class="icard__list"><?php foreach ($lines as $line) : ?><li><?php echo esc_html($line); ?></li><?php endforeach; ?></ul>
      </li>
      <?php endforeach; ?>
    </ul>
    <?php endif; ?>
    <?php if ($more > 0) : ?>
    <p class="cat__more"><span><?php echo (int) $more; ?> more <?php echo esc_html($more === 1 ? 'connector' : 'connectors'); ?> of this kind in the full list</span><button type="button" class="btn btn--outline btn--sm" data-open-cat="<?php echo esc_attr($key); ?>" hidden>Show them</button></p>
    <?php endif; ?>
  </div>
  <?php endforeach; ?>
  <details class="dir" data-wall-dir>
    <summary>The full list of <?php echo (int) $cat['counts']['total']; ?> connectors</summary>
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
  </details>
<?php endif; ?>
</div></section>
