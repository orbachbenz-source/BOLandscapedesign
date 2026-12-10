// Home hero: the images on the high ground cross-fade every 2 seconds; "Redraw" replays the contour animation.
(function () {
  var slides = document.querySelectorAll('.hero .slide');
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (slides.length > 1 && !still) {
    var i = 0;
    setInterval(function () {
      slides[i].classList.remove('on');
      i = (i + 1) % slides.length;
      slides[i].classList.add('on');
    }, 2000);
  }
  var redraw = document.getElementById('redraw');
  var g = document.getElementById('contours');
  if (redraw && g) {
    redraw.addEventListener('click', function () {
      g.setAttribute('class', g.getAttribute('class') === 'ga' ? 'gb' : 'ga');
    });
  }
})();
