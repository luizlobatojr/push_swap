/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   select_strategy.c                                  :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/20 19:40:31 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/20 23:36:14 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"

t_strategy	ft_select_adaptive(int size, double disorder)
{
	if (size <= 10)
		return (STRATEGY_SIMPLE);
	if (disorder < 0.2)
		return (STRATEGY_SIMPLE);
	if (disorder < 0.5)
		return (STRATEGY_MEDIUM);
	if (size <= 100)
		return (STRATEGY_SIMPLE);
	return (STRATEGY_MEDIUM);
}
