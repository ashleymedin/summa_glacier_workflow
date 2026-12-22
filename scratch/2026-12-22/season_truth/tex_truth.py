#!/usr/bin/env python3
"""Writes the image and daily-cycle checks of 22 December into glacier_forcing_runs.tex: tex_truth.py <tex>."""
import sys
f = sys.argv[1]; s = open(f).read()
def sub(a, b): 
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
sub("So the reach's width, depth and shade are not the cause: the water has to reach it warmer, or less of it cold.", "So the reach alone cannot be the cause (its width is part of it at Wolverine, below): most of the heat has to reach it with the water.")
sub("and the sensor's coldest days stay near 0~\\textdegree C. The cause is open.\n", r"""and the sensor's coldest days stay near 0~\textdegree C. Most of it is the ice front's retreat (below).

\textbf{The three gauges miss in different ways (22 December).} The mean daily cycle separates them (\cref{fig:dailycycles}, from the USGS instantaneous values; \texttt{scratch/2026-12-22/season\_truth}).
Wolverine is too cold only by day: in July its daily peak is 0.72~K cold and its nightly low 0.09~K, and its daily swing is 0.16~K against the gauge's 0.79. It lacks sun on shallow water.
Lemon Creek is 1.4~K cold at every hour with about the right swing, so it lacks water that arrives warm. Slate Creek has the right swing but peaks three to four hours early.
Gulkana's 2006 record has only daily means and predates Sentinel-2, so it cannot be checked this way.

\begin{figure}[h]
\centering
\includegraphics[width=\textwidth]{figs/daily_cycles.pdf}
\caption{The mean daily cycle of July's water temperature at three gauges, on the hours the gauge and every run have: the gauge (black), the added-data setups' 16t picks (orange) and the same trials with the channel at its measured width (blue).
Wolverine 2016--26, Lemon Creek 2019--26, Slate Creek 2014--26. The vertical scales differ, and Slate Creek's does not start at zero (\texttt{plot\_cycles.py}).}
\label{fig:dailycycles}
\end{figure}

\textbf{Wolverine's channel is 11--12~m wide, not 5.} The 5~m was a placeholder. The gauge's cableway measurements since 2018 give 11.3--12.2~m at 5--16~m$^3$~s$^{-1}$, and the 1~m image 8--15~m between the lake and the gauge; the wider sections USGS wades, 25--44~m, are 0.5--1~km downstream.
At 11.5~m, with nothing else changed, the trial scores 0.42~K over WY2016--22 and 0.47 held out (0.44 and 0.57 before), the nights stay right, July's swing doubles to 0.33~K and discharge is the same.
The general setup gains too (0.72 to 0.67~K over the record). Lemon Creek's 12.5~m, against 16--19~m measured near its gauge, was widened by 1.3: 1.20 to 1.09~K, its daily swing then right.
A 2.25~m deep lake in place of 9.2~m does not help Wolverine (0.47 and 0.63~K).

\textbf{The real ice front retreats through the record; the model's jumps early and stops.} On Sentinel-2 the front goes from 1270~m above the gauge in 2018 to 2215~m in 2026 and climbs a 110~m step in the bed (\cref{fig:wolvtruth}). The model's goes from 1146 to 1913~m in one year, 2016--17, and then hardly moves.
Moving the modelled reach's length and fall to the imaged front, with only the heat of the added water surface and the added fall, brings the July, August and September trends from 0.29, 0.18 and 0.20 to 0.57, 0.47 and 0.49~K per decade, against the gauge's 0.71, 0.50 and 0.45.
June stays short, 0.23 against 0.91. The fronts of 2016 and 2017 are extrapolated; from 2018 on alone the trends are 0.67, 0.54 and 0.44 against 0.68, 0.39 and 0.42. Holding sun, air temperature, flow and specific conductance fixed leaves the gauge's trend as it is (July 0.68~K per decade; \texttt{trend\_attrib.py}), so neither the weather nor more groundwater explains it.

\textbf{In May the side channels are under snow.} Sentinel-2 has 91\% of the ground along them under snow in May, 46\% in June and 20\% in July, so the tributary test's warm May is an artifact of open water. If the tributary warms only where its channels are free of snow, the heat held back, 8--44~TJ a year, is about what melting the snow of a 24~m wide corridor takes (29~TJ for 1~m of water).
Added to the measured width and the imaged front, every month from May to October comes within 0.16~K and the RMSE is 0.39~K over WY2016--22 and 0.37 held out.
Only the width is a model run: the front and the snow-covered tributary are added offline, and no parameter was refitted. The daily swing is still less than half the gauge's.

\begin{figure}[h]
\centering
\includegraphics[width=\textwidth]{figs/wolverine_truth.pdf}
\caption{Wolverine's stream against the images. (a) The ice edge on late-summer Sentinel-2 scenes, on Esri World Imagery. (b) The ice front's distance above the gauge along the stream's path: the median of each year's clear August--September scenes, one Landsat scene of 2010, and the 16t pick's.
(c) July--September water temperature by year (2025 has no record) and (d) its mean bias by month: the gauge, the 16t pick, and the sum of the measured width, the imaged front and a tributary held at freezing where its channels are under snow (offline, not a run).
(e) The share of the ground along the side channels under snow on every clear scene of 2016--2026, with its 10-day median (\texttt{plot\_wolverine.py}).}
\label{fig:wolvtruth}
\end{figure}

\textbf{Lemon Creek lacks warm water, and it is not the snow's doing.} On Sentinel-2 half of the upland is bare 19--30~days later than in the 16t pick in four of its seven bands, within a day in two, and earlier only in the low forest, where the canopy hides the ground. So the model does not hold too much upland snow, although its searches warm the stream by removing it; raising the upland snowfall to 1.7 makes June and July 0.2--0.4~K colder.
The images show no lake the model lacks (0.165~km$^2$ of open water, all in Thomas Glacier's three), and glaciers 10--14\% smaller than the model's in 2017--20.
In the model about two thirds of July's upland water leaves through the aquifer at 1.9~\textdegree C while its ground surface is at 8.9~\textdegree C.
A soil of 1.5 rather than 4~m warms August and September by 0.3--0.4~K but cools June (1.09 to 1.03~K); at Wolverine it does not help (0.45 and 0.50~K). More rain (a multiplier of 1.86, the general setup's own) brings the flow from 83 to 104\% of the gauge's, the NSE from 0.64 to 0.73 and September's bias to $-0.41$~K.
June and July are still 1.0--1.3~K cold. One untested idea is patchy snow: the images have half to a quarter of the upland under snow in those months, so real meltwater crosses warm bare ground, while a model band is either covered or bare.

\textbf{The groundwater's share.} Wolverine's specific conductance, mixed between 14 (melt) and 84~$\mu$S~cm$^{-1}$ (the lowest flows), puts groundwater at about 1.0~m$^3$~s$^{-1}$ in September and October, against 0.14 from the model's aquifer and 0.5 from its whole upland (\texttt{groundwater\_sc.py}). It is an upper bound, as water from under the glacier also carries solutes in autumn.

""")
sub("sets it on every stream case it builds; the cases built before 3 December still have 0.01.", r"""sets it on every stream case it builds. \textbf{Until 22 December no run used it:} SUMMA had mizuRoute read the topology's channel variables only with lake simulation on, so every stream run, round 16t included, ran at $n=0.01$ in open water. With the fix (branch \texttt{channel-roughness}, \texttt{3dfbc2a8}, not merged)
Slate Creek's July velocities are 0.55--0.61~m~s$^{-1}$, as measured, in place of 1.8--2.7. On the 16t picks the monthly mean temperatures move by about 0.1~K or less and the RMSE by 0.02~K, so the picks stand. Slate Creek's daily peak comes two hours later, over half of the gap, but its July swing falls from 4.3 to 2.7~K against the gauge's 4.0.""")
sub("The gauge's warming through the decade is not reproduced either.", "The gauge's warming through the decade is not reproduced either; both are taken up below.")
open(f, "w").write(s)
