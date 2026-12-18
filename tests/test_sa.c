/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_sa.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 05:34:41 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/17 10:41:07 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

int	main(void)
{
	t_stack	a;
	t_node	*node;

	ft_stack_init(&a);
	node = ft_node_new(10);
	ft_stack_add_back(&a, node);
	node = ft_node_new(20);
	ft_stack_add_back(&a, node);
	node = ft_node_new(30);
	ft_stack_add_back(&a, node);
	printf("Antes: %d %d %d\n",
		a.top->value, a.top->next->value, a.top->next->next->value);
	sa(&a);
	printf("Depois: %d %d %d\n",
		a.top->value, a.top->next->value, a.top->next->next->value);
	ft_stack_clear(&a);
	return (0);
}
