<?php
/**
 * FILE: wordpress/wp-content/themes/weam/template-parts/step-screen.php
 * DOES: Draws the computer screen shown beside each of the three steps in "Three moves. Nothing to rip out." (connect, match, assign), so each step has a picture that says what the step does.
 * HOLDS: One inline SVG per kind in $args['kind']. "connect": a stack seen from the side, your tools at the bottom, a read-only glass sheet with an eye over them and weam|FinanceOS on top, arrows
 *       that only go up (it reads, it never writes back). "match": reported, recorded and deposited bars for three units, the one short bar completed with the missing piece in red and a Gap
 *       tag. "assign": three open items each with a named owner, and an escalation timeline that ends in a red dot. Shapes and short words only: no number, no percent, no money, no customer, so the
 *       drawing makes no claim (docs/CLAIMS_REGISTER.md row 43). Strong brown outlines so it reads on the yellow panel. Every text sits in its own space (a test measures them) and the SVG is
 *       scaled whole, never cropped. The bars and timelines grow once when the screen is first seen (CSS in sections.css, only for visitors who allow motion).
 */
defined('ABSPATH') || exit;
$kind = (string) ($args['kind'] ?? '');
$label = ['connect' => 'A computer screen titled Connections: a stack seen from the side. Your tools sit at the bottom, a read-only glass sheet with an eye is laid over them, and weam FinanceOS sits on top. Arrows only point up, because it reads and never writes back.',
          'match'   => 'A computer screen titled Royalty match, on demo data: three bars for each of three units (reported, recorded and deposited). Two units have bars of equal height; one has a short reported bar with the missing piece in red and a Gap tag.',
          'assign'  => 'A computer screen titled Exceptions: three open gaps, each with a named owner, above an escalation timeline that ends in a red dot.'][$kind] ?? '';
if ($label === '') { return; }
$title = ['connect' => 'Connections', 'match' => 'Royalty match', 'assign' => 'Exceptions'][$kind];
?>
<svg class="art art--screen" viewBox="0 0 640 420" role="img" aria-label="<?php echo esc_attr($label); ?>" preserveAspectRatio="xMidYMid meet">
  <rect class="art-stand art-edge" x="292" y="366" width="56" height="28"/><rect class="art-stand art-edge" x="226" y="390" width="188" height="14" rx="7"/>
  <rect class="art-frame" x="20" y="8" width="600" height="362" rx="18"/>
  <rect class="art-glass" x="34" y="22" width="572" height="334" rx="9"/>
  <circle class="art-red" cx="56" cy="42" r="6"/><circle class="art-yellow art-edge" cx="76" cy="42" r="6"/><circle class="art-blue art-edge" cx="96" cy="42" r="6"/>
  <text class="art-text art-h" x="122" y="49"><?php echo esc_html($title); ?></text>
<?php if ($kind === 'connect') : ?>
  <rect class="art-yellow art-edge" x="470" y="26" width="118" height="32" rx="16"/><text class="art-text art-s art-b" x="529" y="48" text-anchor="middle">Read-only</text>
  <!-- the stack: your tools at the bottom, a read-only glass sheet over them, weam|FinanceOS on top; arrows only go up -->
  <polygon class="art-ink" points="100,276 230,312 230,322 100,286"/><polygon class="art-ink" points="230,312 360,276 360,286 230,322"/><polygon class="art-card art-edge" points="100,276 230,240 360,276 230,312"/>
  <polygon class="art-ink" points="134,270 160,280 160,286 134,276"/><polygon class="art-ink" points="160,280 186,270 186,276 160,286"/><polygon class="art-yellow art-edge" points="134,270 160,260 186,270 160,280"/>
  <polygon class="art-ink" points="204,270 230,280 230,286 204,276"/><polygon class="art-ink" points="230,280 256,270 256,276 230,286"/><polygon class="art-blue art-edge" points="204,270 230,260 256,270 230,280"/>
  <polygon class="art-ink" points="274,270 300,280 300,286 274,276"/><polygon class="art-ink" points="300,280 326,270 326,276 300,286"/><polygon class="art-gray art-edge" points="274,270 300,260 326,270 300,280"/>
  <polygon class="art-ink" points="100,192 230,228 230,238 100,202"/><polygon class="art-ink" points="230,228 360,192 360,202 230,238"/><polygon class="art-blue art-edge" points="100,192 230,156 360,192 230,228"/>
  <g class="art-flow">
    <line x1="160" y1="254" x2="160" y2="149"/><polygon points="152,150 160,137 168,150"/>
    <line x1="230" y1="254" x2="230" y2="169"/><polygon points="222,170 230,157 238,170"/>
    <line x1="300" y1="254" x2="300" y2="149"/><polygon points="292,150 300,137 308,150"/>
  </g>
  <path class="art-eye" d="M200 192Q230 166 260 192Q230 218 200 192Z"/><circle class="art-ink" cx="230" cy="192" r="9"/><circle class="art-paper" cx="233" cy="189" r="3"/>
  <polygon class="art-ink" points="100,108 230,144 230,154 100,118"/><polygon class="art-ink" points="230,144 360,108 360,118 230,154"/><polygon class="art-yellow art-edge" points="100,108 230,72 360,108 230,144"/>
  <polygon class="art-card art-edge" points="208,108 230,98 252,108 230,118"/><path class="art-tick-ink" d="M222 108L228 113L240 102"/>
  <line class="art-lead" x1="368" y1="108" x2="384" y2="108"/>
  <text class="art-text art-s art-b" x="392" y="106">weam|FinanceOS</text><text class="art-muted" x="392" y="128">matches what it reads</text>
  <line class="art-lead" x1="368" y1="192" x2="384" y2="192"/>
  <text class="art-text art-s art-b" x="392" y="190">Read-only glass</text><text class="art-muted" x="392" y="212">looks, never touches</text>
  <line class="art-lead" x1="368" y1="276" x2="384" y2="276"/>
  <text class="art-text art-s art-b" x="392" y="274">Your tools</text><text class="art-muted" x="392" y="296">stay as they are</text>
  <text class="art-muted" x="52" y="346">Nothing is replaced. Nothing is written back.</text>
<?php elseif ($kind === 'match') : ?>
  <rect class="art-yellow art-edge" x="476" y="26" width="112" height="32" rx="16"/><text class="art-text art-s art-b" x="532" y="48" text-anchor="middle">Demo data</text>
  <?php foreach ([['art-blue', 'Reported', 52], ['art-yellow', 'Recorded', 172], ['art-ink', 'Deposited', 292]] as [$cls, $name, $x]) : ?>
    <rect class="<?php echo esc_attr($cls . ' art-edge'); ?>" x="<?php echo (int) $x; ?>" y="78" width="14" height="14" rx="3"/><text class="art-muted" x="<?php echo (int) ($x + 22); ?>" y="90"><?php echo esc_html($name); ?></text>
  <?php endforeach; ?>
  <g aria-hidden="true"><line class="art-line" x1="52" x2="588" y1="296" y2="296"/><line class="art-line art-dash" x1="52" x2="588" y1="244" y2="244"/><line class="art-line art-dash" x1="52" x2="588" y1="192" y2="192"/><line class="art-line art-dash" x1="52" x2="588" y1="140" y2="140"/></g>
  <g class="scr-bars">
  <?php foreach ([['Unit 12', 160, [120, 120, 120]], ['Unit 41', 320, [78, 132, 132]], ['Unit 77', 480, [96, 96, 96]]] as [$unit, $cx, $hs]) :
      foreach ($hs as $k => $h) : $x = $cx - 61 + $k * 44; $cls = ['art-blue', 'art-yellow', 'art-ink'][$k]; ?>
    <rect class="<?php echo esc_attr($cls . ' art-edge art-grow'); ?>" x="<?php echo (int) $x; ?>" y="<?php echo (int) (296 - $h); ?>" width="34" height="<?php echo (int) $h; ?>" rx="4"/>
  <?php endforeach; endforeach; ?>
  </g>
  <rect class="art-red art-dash art-pop" x="259" y="164" width="34" height="54" rx="4"/>
  <rect class="art-reddeep art-pop" x="288" y="116" width="64" height="28" rx="14"/><text class="art-text art-s art-b art-on-ink art-pop" x="320" y="136" text-anchor="middle">Gap</text>
  <?php foreach ([['Unit 12', 160], ['Unit 41', 320], ['Unit 77', 480]] as [$unit, $cx]) : ?>
    <text class="art-text art-s art-b" x="<?php echo (int) $cx; ?>" y="322" text-anchor="middle"><?php echo esc_html($unit); ?></text>
  <?php endforeach; ?>
<?php elseif ($kind === 'assign') : ?>
  <rect class="art-yellow art-edge" x="438" y="26" width="150" height="32" rx="16"/><text class="art-text art-s art-b" x="513" y="48" text-anchor="middle">Owner named</text>
  <g class="scr-rows">
  <?php foreach ([['Unit 41', 'Finance lead'], ['Unit 12', 'Data lead'], ['Unit 77', 'Finance lead']] as $i => [$unit, $who]) : $y = 74 + $i * 52; ?>
    <g>
      <rect class="art-card" x="50" y="<?php echo (int) $y; ?>" width="540" height="44" rx="9"/>
      <circle class="art-red art-edge" cx="76" cy="<?php echo (int) ($y + 22); ?>" r="9"/>
      <text class="art-text art-s art-b" x="102" y="<?php echo (int) ($y + 28); ?>"><?php echo esc_html($unit); ?></text>
      <rect class="art-blue art-edge" x="232" y="<?php echo (int) ($y + 8); ?>" width="150" height="28" rx="14"/><text class="art-text art-s" x="307" y="<?php echo (int) ($y + 28); ?>" text-anchor="middle"><?php echo esc_html($who); ?></text>
      <text class="art-text art-s art-b" x="572" y="<?php echo (int) ($y + 28); ?>" text-anchor="end">Open</text>
    </g>
  <?php endforeach; ?>
  </g>
  <text class="art-muted" x="52" y="262">Escalation clock</text>
  <rect class="art-blue art-edge" x="52" y="274" width="536" height="14" rx="7"/>
  <rect class="art-yellow art-edge art-run" x="52" y="274" width="376" height="14" rx="7"/>
  <circle class="art-ring-red" cx="470" cy="281" r="16"/><circle class="art-red art-edge art-pop" cx="470" cy="281" r="9"/>
  <text class="art-text art-s" x="52" y="322">Assigned</text><text class="art-text art-s" x="470" y="322" text-anchor="middle">Escalates</text>
<?php endif; ?>
</svg>
