function textToColor(word) {
  let a = 0;
  for (let char of word) {
    a += char.charCodeAt(0);
  }

  const minValue = 100;
  const restValue = 256 - minValue;

  a = a ** 3;
  let b = minValue + (a % restValue);
  a = minValue + Math.floor(a / restValue);
  let c = minValue + (a % restValue);
  a = minValue + (Math.floor(a / restValue) % restValue);

  return `rgb(${a},${b},${c})`;
}

function scrollToX($container, $target) {
  const x =
    $target.offset().left -
    $container.offset().left +
    $container.scrollLeft();

  $container.animate({scrollLeft: x}, 100);
}

export {
  scrollToX,
  textToColor
}